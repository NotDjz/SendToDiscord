@echo off
:: Paths are read before delayed expansion is on: it would strip a ! from them (C:\Users\Jo!e).
setlocal
:: cmd looks for a command in the starting folder before PATH: an ffmpeg.exe planted beside a video would run.
set "NoDefaultCurrentDirectoryInExePath=1"
:: The FFmpeg installed beside this script comes first; the one on PATH is the fallback.
set "PATH=%~dp0;%PATH%"
set "LOGROOT=%TEMP%"
setlocal enabledelayedexpansion
chcp 65001 >nul
title SendToDiscord
echo SendToDiscord - created by logblast

:: ============================================================
::  Target size in MB. Discord free = 20 MB (since August 2026),
::  Nitro Basic = 50, Nitro = 500. Keep some headroom.
:: ============================================================
set "TARGET_MB=19"
set "AUDIO_KBPS=96"

:: Every way out is exit, which ends cmd itself, never a return to it. Explorer quotes a path only if it holds a
:: space: for clip&calc&.mp4 the cmd that started this script splits its line, and would run calc after it.
where ffmpeg >nul 2>&1 || (echo ERROR: ffmpeg not found beside this script or on PATH. & pause & exit 1)
where ffprobe >nul 2>&1 || (echo ERROR: ffprobe not found beside this script or on PATH. & pause & exit 1)

if "%~1"=="" (
    echo Right-click one or more videos, then Send to ^> SendToDiscord.
    pause
    exit
)

:: Target size in kilobits (1 MB = 1048576 bytes = ~8388 kbit)
set /a "TARGET_KBIT=TARGET_MB * 8388"

:loop
if "%~1"=="" goto end
:: File names are printed only through !delayed! variables: a %~1 expansion is parsed, so & would run
:: the rest of the name as a command and ) would close a block.
set "INPUT=%~1"
set "NAME=%~nx1"
set "OUTPUT=%~dpn1_discord.mp4"
set "OUTNAME=%~n1_discord.mp4"
set "AUDIO=!AUDIO_KBPS!"
echo.
echo ============================================
echo  !NAME!
echo ============================================

:: 1. Exact duration from ffprobe (e.g. 26.040000). Anything but digits and a dot (N/A) is unreadable.
set "DUR="
for /f "delims=" %%d in ('ffprobe -v error -show_entries format^=duration -of default^=nw^=1:nk^=1 "!INPUT!"') do set "DUR=%%d"
if not defined DUR goto noduration
for /f "delims=0123456789." %%x in ("!DUR!") do goto noduration

:: To hundredths of a second (batch only has integers). The leading 1 stops a fraction like 08 being read as octal.
for /f "tokens=1,2 delims=." %%a in ("!DUR!") do (
    set "SEC=%%a"
    set "FRAC=%%b00"
)
set /a "DUR_CS=SEC * 100 + 1!FRAC:~0,2! - 100"
if !DUR_CS! LSS 1 set "DUR_CS=1"

:: 2. Total bitrate (with a 5 %% margin for the container overhead)
set /a "TOTAL_KBPS=TARGET_KBIT * 95 / DUR_CS"
set /a "VIDEO_KBPS=TOTAL_KBPS - AUDIO"

:: 3. Resolution and fps matched to the available bitrate
::    (2K/60 fps at 200 kbps is a mush of pixels)
if !VIDEO_KBPS! GEQ 4000 (
    set "MAXH=1080" & set "FPS=60"
) else if !VIDEO_KBPS! GEQ 2000 (
    set "MAXH=1080" & set "FPS=30"
) else if !VIDEO_KBPS! GEQ 1000 (
    set "MAXH=720"  & set "FPS=30"
) else if !VIDEO_KBPS! GEQ 500 (
    set "MAXH=480"  & set "FPS=30"
) else (
    set "MAXH=360"  & set "FPS=24"
    set "AUDIO=64"
    if !VIDEO_KBPS! LSS 150 (
        echo WARNING: video too long for %TARGET_MB% MB, the quality will be poor.
        set "VIDEO_KBPS=150"
    )
)

echo Duration: !DUR! s  ^|  Video: !VIDEO_KBPS! kbps  ^|  Max !MAXH!p / !FPS! fps

set "VF=scale=-2:'min(!MAXH!,ih)':flags=lanczos"
set "COMMON=-c:v libx264 -preset slow -b:v !VIDEO_KBPS!k -pix_fmt yuv420p -fpsmax !FPS! -vf "!VF!""

:: A folder of its own for the pass log, so two runs at once never share one. mkdir fails if the folder exists:
:: two runs that drew the same number (cmd seeds %RANDOM% from the clock) then differ on the next draw.
set "TRIES=0"
:mklog
set /a "TRIES+=1"
set "PASSDIR=!LOGROOT!\discord2pass-!RANDOM!!RANDOM!"
mkdir "!PASSDIR!" 2>nul && goto encode
if !TRIES! LSS 20 goto mklog
:: That last folder is another run's, or cannot be made: not ours to remove.
set "PASSDIR="
goto failed

:: 4. Two-pass encode into a .part file, renamed only once both passes succeed: a failure leaves neither a
::    truncated file nor an older output reported as this run's result.
:encode
echo Pass 1/2...
ffmpeg -hide_banner -loglevel error -stats -y -i "!INPUT!" !COMMON! -pass 1 -passlogfile "!PASSDIR!\pass" -an -f null NUL || goto failed
echo Pass 2/2...
ffmpeg -hide_banner -loglevel error -stats -y -i "!INPUT!" !COMMON! -pass 2 -passlogfile "!PASSDIR!\pass" -c:a aac -b:a !AUDIO!k -movflags +faststart -f mp4 "!OUTPUT!.part" || goto failed
move /y "!OUTPUT!.part" "!OUTPUT!" >nul || goto failed

rd /s /q "!PASSDIR!" 2>nul
for %%f in ("!OUTPUT!") do set /a "SIZE_KB=%%~zf / 1024"
echo OK: !OUTNAME! ^(!SIZE_KB! KB^)
goto next

:noduration
echo Cannot read the duration. File skipped.
goto next

:failed
if defined PASSDIR rd /s /q "!PASSDIR!" 2>nul
del "!OUTPUT!.part" 2>nul
echo FAILED: !NAME! could not be compressed.

:next
shift
goto loop

:end
echo.
echo Done.
pause
exit

@echo off
setlocal enabledelayedexpansion
chcp 65001 >nul
title Compresseur Discord

:: ============================================================
::  Taille cible en Mo. Discord gratuit = 20 Mo (depuis aout 2026)
::  Nitro Basic = 50, Nitro = 500. Garder un peu de marge.
:: ============================================================
set "TARGET_MB=19"
set "AUDIO_KBPS=96"

where ffmpeg >nul 2>&1 || (echo ERREUR : ffmpeg introuvable dans le PATH. & pause & exit /b)
where ffprobe >nul 2>&1 || (echo ERREUR : ffprobe introuvable dans le PATH. & pause & exit /b)

if "%~1"=="" (
    echo Glisse une ou plusieurs videos sur ce fichier .bat
    pause
    exit /b
)

:: Taille cible en kilobits (1 Mo = 1048576 octets = ~8388 kbit)
set /a "TARGET_KBIT=TARGET_MB * 8388"

:loop
if "%~1"=="" goto end
set "INPUT=%~1"
set "OUTPUT=%~dpn1_discord.mp4"
echo.
echo ============================================
echo  %~nx1
echo ============================================

:: 1. Duree exacte avec ffprobe (ex : 26.040000)
set "DUR="
for /f "delims=" %%d in ('ffprobe -v error -show_entries format^=duration -of default^=nw^=1:nk^=1 "%INPUT%"') do set "DUR=%%d"
if not defined DUR (
    echo Impossible de lire la duree. Fichier ignore.
    goto next
)

:: Conversion en centiemes de seconde (le batch ne gere que les entiers)
for /f "tokens=1,2 delims=." %%a in ("!DUR!") do (
    set "SEC=%%a"
    set "FRAC=%%b00"
)
set /a "DUR_CS=SEC * 100 + 1!FRAC:~0,2! - 100"
if !DUR_CS! LSS 1 set "DUR_CS=1"

:: 2. Debit total (avec 5 %% de marge pour l'en-tete du fichier)
set /a "TOTAL_KBPS=TARGET_KBIT * 95 / DUR_CS"
set /a "VIDEO_KBPS=TOTAL_KBPS - AUDIO_KBPS"

:: 3. Resolution et fps adaptes au debit disponible
::    (c'est ce qui manquait : 2K/60fps a 200 kbps = bouillie de pixels)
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
    set "AUDIO_KBPS=64"
    if !VIDEO_KBPS! LSS 150 (
        echo ATTENTION : video trop longue pour %TARGET_MB% Mo, la qualite sera mauvaise.
        set "VIDEO_KBPS=150"
    )
)

echo Duree : !DUR! s  ^|  Video : !VIDEO_KBPS! kbps  ^|  Max !MAXH!p / !FPS! fps

set "VF=scale=-2:'min(!MAXH!,ih)':flags=lanczos"
set "COMMON=-c:v libx264 -preset slow -b:v !VIDEO_KBPS!k -pix_fmt yuv420p -fpsmax !FPS! -vf "!VF!""
set "PASSLOG=%TEMP%\discord2pass"

:: 4. Compression en 2 passes
echo Passe 1/2...
ffmpeg -hide_banner -loglevel error -stats -y -i "%INPUT%" !COMMON! -pass 1 -passlogfile "!PASSLOG!" -an -f null NUL
echo Passe 2/2...
ffmpeg -hide_banner -loglevel error -stats -y -i "%INPUT%" !COMMON! -pass 2 -passlogfile "!PASSLOG!" -c:a aac -b:a !AUDIO_KBPS!k -movflags +faststart "%OUTPUT%"

del "!PASSLOG!*" 2>nul
set "AUDIO_KBPS=96"

if exist "%OUTPUT%" (
    for %%f in ("%OUTPUT%") do set /a "SIZE_KB=%%~zf / 1024"
    echo OK : %~n1_discord.mp4  ^(!SIZE_KB! Ko^)
) else (
    echo ECHEC de la compression.
)

:next
shift
goto loop

:end
echo.
echo Termine.
pause
// What SendToDiscord picks for a video: a port of plan() and tier() in encode.py. tests/test_site.py runs both over
// the same cases, so the page cannot drift from the app.
const KBIT_PER_MB = 8388; // 1 MB = 1048576 bytes = ~8388 kbit
const OVERHEAD_PERCENT = 5;
const DEFAULT_AUDIO_KBPS = 96;
const LOW_AUDIO_KBPS = 64;
const MIN_VIDEO_KBPS = 150;
// [minimum video kbps, max height, fps], best first.
export const TIERS = [
  [4000, 1080, 60],
  [2000, 1080, 30],
  [1000, 720, 30],
  [500, 480, 30],
];
export const LOWEST = [360, 24];

export function tier(videoKbps) {
  for (const [floor, height, fps] of TIERS) {
    if (videoKbps >= floor) return [height, fps];
  }
  return LOWEST;
}

// durationCs: the video's length in whole centiseconds; targetMb: 19, 48 or 480.
export function plan(durationCs, targetMb, audioKbps = DEFAULT_AUDIO_KBPS) {
  const total = Math.floor((targetMb * KBIT_PER_MB * (100 - OVERHEAD_PERCENT)) / Math.max(durationCs, 1));
  const video = total - audioKbps;
  const [maxHeight, fps] = tier(video);
  if (maxHeight !== LOWEST[0] || fps !== LOWEST[1]) {
    return { videoKbps: video, audioKbps, maxHeight, fps, tooLong: false };
  }
  return {
    videoKbps: Math.max(video, MIN_VIDEO_KBPS),
    audioKbps: LOW_AUDIO_KBPS,
    maxHeight,
    fps,
    tooLong: video < MIN_VIDEO_KBPS,
  };
}

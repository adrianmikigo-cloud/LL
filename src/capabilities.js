// Browser capability detection. Everything in this app is gated on real
// capability checks — we never promise a codec/resolution the browser
// cannot actually encode.

export async function detectCapabilities() {
  const caps = {
    webCodecs: typeof window !== 'undefined' && 'VideoEncoder' in window && 'VideoDecoder' in window,
    videoEncoder: false,
    audioEncoder: false,
    h264Encode: false,
    vp9Encode: false,
    vp8Encode: false,
    aacEncode: false,
    mp3Encode: false,
    opusEncode: false,
    h264Decode: false,
    vp9Decode: false,
    vp8Decode: false,
    offscreenCanvas: typeof window !== 'undefined' && 'OffscreenCanvas' in window,
    worker: typeof window !== 'undefined' && 'Worker' in window,
    indexedDB: typeof window !== 'undefined' && 'indexedDB' in window,
    hardwareConcurrency: navigator.hardwareConcurrency || 4,
    deviceMemory: navigator.deviceMemory || null, // GB, Chrome only
    storageEstimate: null,
    isSecureContext: window.isSecureContext,
    userAgent: navigator.userAgent,
    browser: detectBrowser(),
    maxEncoderPixels: 0, // filled by probing
    warnings: [],
  };

  if (caps.webCodecs) {
    try { caps.videoEncoder = true; } catch { /* noop */ }
    try { caps.audioEncoder = true; } catch { /* noop */ }

    caps.h264Encode = await probeVideoEncoder('avc1.640028', 1280, 720);
    caps.vp9Encode = await probeVideoEncoder('vp09.00.10.08', 1280, 720);
    caps.vp8Encode = await probeVideoEncoder('vp8', 1280, 720);
    caps.h264Decode = await probeVideoDecoder('avc1.640028');
    caps.vp9Decode = await probeVideoDecoder('vp09.00.10.08');
    caps.vp8Decode = await probeVideoDecoder('vp8');
    caps.aacEncode = await probeAudioEncoder('mp4a.40.2', 2, 48000);
    caps.mp3Encode = await probeAudioEncoder('mp3', 2, 44100);
    caps.opusEncode = await probeAudioEncoder('opus', 2, 48000);

    // Probe the largest encoder frame size the device accepts (for 4K gating).
    caps.maxEncoderPixels = await probeMaxEncoderPixels(caps);
  }

  try {
    if (navigator.storage?.estimate) {
      const est = await navigator.storage.estimate();
      caps.storageEstimate = { quota: est.quota || 0, usage: est.usage || 0 };
    }
  } catch { /* ignore */ }

  if (!caps.webCodecs) {
    caps.warnings.push('WebCodecs is not available in this browser — video export is disabled. Use Chrome, Edge or Firefox 130+.');
  }
  if (!caps.h264Encode && !caps.vp9Encode && !caps.vp8Encode) {
    caps.warnings.push('No hardware/software video encoder was detected — export will be unavailable.');
  }
  if (!caps.aacEncode && !caps.mp3Encode && !caps.opusEncode) {
    caps.warnings.push('No audio encoder detected — export will be unavailable.');
  }
  if (!window.isSecureContext) {
    caps.warnings.push('This page is not a secure context. WebCodecs requires HTTPS or localhost.');
  }
  if (caps.storageEstimate && caps.storageEstimate.quota > 0 && caps.storageEstimate.quota < 2e9) {
    caps.warnings.push('Browser storage quota is small — large media libraries may not fit. Keep clip count moderate.');
  }

  return caps;
}

function detectBrowser() {
  const ua = navigator.userAgent;
  if (/Edg\//.test(ua)) return 'Edge';
  if (/Chrome\//.test(ua) && !/Chromium/.test(ua)) return 'Chrome';
  if (/Firefox\//.test(ua)) return 'Firefox';
  if (/Safari\//.test(ua) && !/Chrome\//.test(ua)) return 'Safari';
  return 'Unknown';
}

async function probeVideoEncoder(codec, width, height) {
  try {
    const ok = await VideoEncoder.isConfigSupported({
      codec,
      width,
      height,
      bitrate: 5_000_000,
      framerate: 30,
      hardwareAcceleration: 'no-preference',
    });
    return !!ok.supported;
  } catch {
    return false;
  }
}

async function probeVideoDecoder(codec) {
  try {
    const ok = await VideoDecoder.isConfigSupported({ codec });
    return !!ok.supported;
  } catch {
    return false;
  }
}

async function probeAudioEncoder(codec, channels, sampleRate) {
  try {
    const ok = await AudioEncoder.isConfigSupported({
      codec,
      numberOfChannels: channels,
      sampleRate,
      bitrate: 128_000,
    });
    return !!ok.supported;
  } catch {
    return false;
  }
}

/**
 * Probe whether the encoder accepts 4K frames. Returns max supported pixels.
 * We try 3840x2160, then 2560x1440, then 1920x1080.
 */
async function probeMaxEncoderPixels(caps) {
  const tries = [
    [3840, 2160],
    [2560, 1440],
    [1920, 1080],
    [1280, 720],
  ];
  for (const [w, h] of tries) {
    const codec = caps.h264Encode ? 'avc1.640033' : caps.vp9Encode ? 'vp09.00.10.08' : 'vp8';
    if (await probeVideoEncoder(codec, w, h)) return w * h;
  }
  return 0;
}

/** Best video codec for MP4 export given capabilities + user preference. */
export function pickVideoCodec(caps, pref) {
  if (!caps) return null;
  const order = pref && pref !== 'auto' ? [pref] : ['avc', 'vp9', 'vp8'];
  for (const c of order) {
    if (c === 'avc' && caps.h264Encode) return { codec: 'avc', container: 'mp4', label: 'H.264 (MP4)' };
    if (c === 'vp9' && caps.vp9Encode) return { codec: 'vp9', container: 'webm', label: 'VP9 (WebM)' };
    if (c === 'vp8' && caps.vp8Encode) return { codec: 'vp8', container: 'webm', label: 'VP8 (WebM)' };
  }
  return null;
}

/** Best audio codec given capabilities + user preference. */
export function pickAudioCodec(caps, pref) {
  if (!caps) return null;
  const order = pref && pref !== 'auto' ? [pref] : ['aac', 'mp3', 'opus'];
  for (const c of order) {
    if (c === 'aac' && caps.aacEncode) return { codec: 'aac', label: 'AAC' };
    if (c === 'mp3' && caps.mp3Encode) return { codec: 'mp3', label: 'MP3' };
    if (c === 'opus' && caps.opusEncode) return { codec: 'opus', label: 'Opus' };
  }
  return null;
}

/**
 * Resolve the effective container. MP4 needs H.264 (or HEVC); WebM needs VP8/VP9.
 * If the picked video and audio codecs disagree on container, prefer MP4 when
 * possible (AAC/MP3 audio), otherwise WebM (Opus audio).
 */
export function resolveContainer(videoPick, audioPick) {
  if (!videoPick || !audioPick) return null;
  const videoContainer = videoPick.container; // 'mp4' | 'webm'
  if (videoContainer === 'mp4') {
    if (audioPick.codec === 'aac' || audioPick.codec === 'mp3') return 'mp4';
    return null; // Opus audio cannot go into MP4 via WebCodecs path in mediabunny
  }
  // webm video
  if (audioPick.codec === 'opus' || audioPick.codec === 'vorbis') return 'webm';
  return null;
}

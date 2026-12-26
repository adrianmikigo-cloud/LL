// Synthesized sound effects via Web Audio API — no audio assets needed.
// Mute preference persisted in localStorage by SaveSystem.
class AudioSynth {
  constructor() {
    this.ctx = null;
    this.master = null;
    this.muted = false;
    this.disabled = false; // set from URL param ?audio=off
    this._noiseBuffer = null;
  }

  /** Diagnostics: silence everything without removing call sites (?audio=off). */
  setDisabled(disabled) {
    this.disabled = !!disabled;
    if (this.disabled && this.master) this.master.gain.value = 0;
  }

  /** One shared noise buffer (1s of white noise) reused by every noise() call —
   *  avoids a per-shot AudioBuffer allocation + random fill loop on the main thread. */
  noiseBuffer() {
    if (!this.ctx) return null;
    if (this._noiseBuffer && this._noiseBuffer.sampleRate === this.ctx.sampleRate) return this._noiseBuffer;
    const len = this.ctx.sampleRate; // 1 second
    const buffer = this.ctx.createBuffer(1, len, this.ctx.sampleRate);
    const data = buffer.getChannelData(0);
    for (let i = 0; i < len; i++) data[i] = (Math.random() * 2 - 1) * (1 - i / len);
    this._noiseBuffer = buffer;
    return this._noiseBuffer;
  }

  /** Must be called from a user gesture at least once. Safe to call anytime: resumes a suspended context. */
  ensure() {
    if (this.disabled) return;
    if (this.ctx) {
      if (this.ctx.state === 'suspended') this.ctx.resume();
      return;
    }
    const AC = window.AudioContext || window.webkitAudioContext;
    this.ctx = new AC();
    this.master = this.ctx.createGain();
    this.master.gain.value = this.muted ? 0 : 0.5;
    this.master.connect(this.ctx.destination);
    if (this.ctx.state === 'suspended') this.ctx.resume();
  }

  setMuted(muted) {
    this.muted = muted;
    if (this.master) this.master.gain.value = muted ? 0 : 0.5;
  }

  toggleMute() {
    this.setMuted(!this.muted);
    return this.muted;
  }

  now() { return this.ctx ? this.ctx.currentTime : 0; }

  tone({ freq = 440, type = 'sine', dur = 0.15, vol = 0.5, slideTo = null, delay = 0 }) {
    if (this.disabled || !this.ctx) return;
    const t0 = this.now() + delay;
    const osc = this.ctx.createOscillator();
    const gain = this.ctx.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(freq, t0);
    if (slideTo) osc.frequency.exponentialRampToValueAtTime(slideTo, t0 + dur);
    gain.gain.setValueAtTime(0.0001, t0);
    gain.gain.exponentialRampToValueAtTime(vol, t0 + 0.01);
    gain.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    osc.connect(gain); gain.connect(this.master);
    osc.start(t0); osc.stop(t0 + dur + 0.05);
  }

  noise({ dur = 0.2, vol = 0.4, delay = 0, lowpass = 1200 }) {
    if (this.disabled || !this.ctx) return;
    const t0 = this.now() + delay;
    const buffer = this.noiseBuffer();
    if (!buffer) return;
    const src = this.ctx.createBufferSource();
    src.buffer = buffer;
    src.loop = true; // shared 1s buffer must loop for longer soundeffects
    const filter = this.ctx.createBiquadFilter();
    filter.type = 'lowpass'; filter.frequency.value = lowpass;
    const gain = this.ctx.createGain();
    gain.gain.setValueAtTime(vol, t0);
    gain.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
    src.connect(filter); filter.connect(gain); gain.connect(this.master);
    src.start(t0);
    src.stop(t0 + dur + 0.02); // shared buffer never ends on its own — stop explicitly
  }

  shoot()      { this.tone({ freq: 880, type: 'square', dur: 0.08, vol: 0.25, slideTo: 320 }); }
  rifleShot()  { this.tone({ freq: 1400, type: 'sawtooth', dur: 0.1, vol: 0.3, slideTo: 400 }); this.noise({ dur: 0.06, vol: 0.2, lowpass: 3000 }); }
  enemyShoot() { this.tone({ freq: 520, type: 'square', dur: 0.09, vol: 0.18, slideTo: 260 }); }
  hit()        { this.tone({ freq: 210, type: 'triangle', dur: 0.06, vol: 0.3, slideTo: 120 }); }
  enemyDie()   { this.tone({ freq: 300, type: 'sawtooth', dur: 0.35, vol: 0.3, slideTo: 60 }); this.noise({ dur: 0.25, vol: 0.25, lowpass: 900 }); }
  playerHurt() { this.tone({ freq: 200, type: 'square', dur: 0.18, vol: 0.35, slideTo: 120 }); }
  dash()       { this.noise({ dur: 0.12, vol: 0.2, lowpass: 1600 }); }
  switchOn()   { this.tone({ freq: 660, type: 'sine', dur: 0.12, vol: 0.4 }); this.tone({ freq: 990, type: 'sine', dur: 0.25, vol: 0.4, delay: 0.1 }); }
  doorOpen()   { this.noise({ dur: 0.9, vol: 0.35, lowpass: 500 }); this.tone({ freq: 90, type: 'sine', dur: 0.9, vol: 0.4, slideTo: 55 }); }
  pickup()     { this.tone({ freq: 720, type: 'triangle', dur: 0.09, vol: 0.35 }); this.tone({ freq: 1080, type: 'triangle', dur: 0.16, vol: 0.35, delay: 0.07 }); }
  portal()     { [523, 659, 784, 1046].forEach((f, i) => this.tone({ freq: f, type: 'sine', dur: 0.4, vol: 0.35, delay: i * 0.12 })); }
  uiSelect()   { this.tone({ freq: 980, type: 'sine', dur: 0.06, vol: 0.2 }); }
  denied()     { this.tone({ freq: 160, type: 'square', dur: 0.12, vol: 0.25 }); }
}

export const audio = new AudioSynth();

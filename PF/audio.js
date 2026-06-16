class SoundManager {
  constructor() {
    this.ctx = null;
    this.winPlayed = false;
    this.overPlayed = false;
  }

  init() {
    if (this.ctx) return;
    try {
      const AudioContextClass = window.AudioContext || window.webkitAudioContext;
      this.ctx = new AudioContextClass();
    } catch (e) {
      console.warn("Web Audio API not supported in this browser.", e);
    }
  }

  resume() {
    this.init();
    if (this.ctx && this.ctx.state === 'suspended') {
      this.ctx.resume();
    }
  }

  // --- LASER ZAP SWEEP ---
  playShoot() {
    this.resume();
    if (!this.ctx) return;

    const t = this.ctx.currentTime;
    const osc = this.ctx.createOscillator();
    const gain = this.ctx.createGain();

    osc.type = 'triangle';
    osc.frequency.setValueAtTime(900, t);
    osc.frequency.exponentialRampToValueAtTime(180, t + 0.13);

    gain.gain.setValueAtTime(0.25, t); // Reduced slightly for web balance
    gain.gain.exponentialRampToValueAtTime(0.01, t + 0.13);

    osc.connect(gain);
    gain.connect(this.ctx.destination);

    osc.start(t);
    osc.stop(t + 0.13);
  }

  // --- SQUARE WAVE BUZZ (Player Hit) ---
  playHitPlayer() {
    this.resume();
    if (!this.ctx) return;

    const t = this.ctx.currentTime;
    const osc = this.ctx.createOscillator();
    const gain = this.ctx.createGain();

    osc.type = 'square';
    osc.frequency.setValueAtTime(160, t);

    gain.gain.setValueAtTime(0.3, t);
    gain.gain.exponentialRampToValueAtTime(0.01, t + 0.22);

    osc.connect(gain);
    gain.connect(this.ctx.destination);

    osc.start(t);
    osc.stop(t + 0.22);
  }

  // --- EXPLOSION (Noise Burst + Low Thump) ---
  playExplosion(duration, volume) {
    this.resume();
    if (!this.ctx) return;

    const t = this.ctx.currentTime;
    
    // 1. White Noise Buffer
    const bufferSize = this.ctx.sampleRate * duration;
    const buffer = this.ctx.createBuffer(1, bufferSize, this.ctx.sampleRate);
    const data = buffer.getChannelData(0);
    for (let i = 0; i < bufferSize; i++) {
      data[i] = Math.random() * 2 - 1;
    }

    const noiseSource = this.ctx.createBufferSource();
    noiseSource.buffer = buffer;

    // Filter white noise
    const filter = this.ctx.createBiquadFilter();
    filter.type = 'lowpass';
    filter.frequency.setValueAtTime(1000, t);
    filter.frequency.exponentialRampToValueAtTime(100, t + duration);

    const noiseGain = this.ctx.createGain();
    noiseGain.gain.setValueAtTime(volume * 0.5, t);
    noiseGain.gain.exponentialRampToValueAtTime(0.01, t + duration);

    noiseSource.connect(filter);
    filter.connect(noiseGain);
    noiseGain.connect(this.ctx.destination);

    // 2. Low Frequency Thump
    const thump = this.ctx.createOscillator();
    const thumpGain = this.ctx.createGain();
    thump.type = 'sine';
    thump.frequency.setValueAtTime(70, t);
    thump.frequency.linearRampToValueAtTime(30, t + 0.15);

    thumpGain.gain.setValueAtTime(volume * 0.6, t);
    thumpGain.gain.exponentialRampToValueAtTime(0.01, t + 0.15);

    thump.connect(thumpGain);
    thumpGain.connect(this.ctx.destination);

    // Start both
    noiseSource.start(t);
    noiseSource.stop(t + duration);
    thump.start(t);
    thump.stop(t + 0.15);
  }

  // --- METALLIC DISH CLANG (Enemy Kill) ---
  playDish() {
    this.resume();
    if (!this.ctx) return;

    const t = this.ctx.currentTime;

    // Layer 3 inharmonic metallic sine tones — gives the "dishh" clang
    const freqs = [820, 1350, 2100];
    freqs.forEach((freq, i) => {
      const osc = this.ctx.createOscillator();
      const gain = this.ctx.createGain();

      osc.type = 'sine';
      osc.frequency.setValueAtTime(freq, t);
      osc.frequency.exponentialRampToValueAtTime(freq * 0.6, t + 0.25);

      const vol = [0.30, 0.20, 0.10][i];
      gain.gain.setValueAtTime(vol, t);
      gain.gain.exponentialRampToValueAtTime(0.001, t + 0.25);

      osc.connect(gain);
      gain.connect(this.ctx.destination);
      osc.start(t);
      osc.stop(t + 0.25);
    });

    // Short high-frequency noise burst for the sharp "sh" attack
    const bufSize = Math.floor(this.ctx.sampleRate * 0.04);
    const buf = this.ctx.createBuffer(1, bufSize, this.ctx.sampleRate);
    const data = buf.getChannelData(0);
    for (let i = 0; i < bufSize; i++) data[i] = Math.random() * 2 - 1;

    const noise = this.ctx.createBufferSource();
    noise.buffer = buf;

    const hpf = this.ctx.createBiquadFilter();
    hpf.type = 'highpass';
    hpf.frequency.setValueAtTime(3000, t);

    const noiseGain = this.ctx.createGain();
    noiseGain.gain.setValueAtTime(0.35, t);
    noiseGain.gain.exponentialRampToValueAtTime(0.001, t + 0.04);

    noise.connect(hpf);
    hpf.connect(noiseGain);
    noiseGain.connect(this.ctx.destination);
    noise.start(t);
    noise.stop(t + 0.04);
  }

  playHitEnemy() {
    this.playDish();
    this.playExplosion(0.20, 0.30);
  }

  playHitBoss() {
    this.playExplosion(0.40, 0.60);
  }

  // --- FOOTSTEP ---
  playMove() {
    this.resume();
    if (!this.ctx) return;

    const t = this.ctx.currentTime;
    const duration = 0.07;

    // 1. Low Thump (Sine Wave sweep)
    const osc = this.ctx.createOscillator();
    const oscGain = this.ctx.createGain();
    osc.type = 'sine';
    osc.frequency.setValueAtTime(120, t);
    osc.frequency.exponentialRampToValueAtTime(40, t + duration);

    oscGain.gain.setValueAtTime(0.12, t);
    oscGain.gain.exponentialRampToValueAtTime(0.001, t + duration);

    osc.connect(oscGain);
    oscGain.connect(this.ctx.destination);
    osc.start(t);
    osc.stop(t + duration);

    // 2. Texture Crunch (Filtered White Noise Buffer)
    const bufferSize = Math.floor(this.ctx.sampleRate * duration);
    const buffer = this.ctx.createBuffer(1, bufferSize, this.ctx.sampleRate);
    const data = buffer.getChannelData(0);
    for (let i = 0; i < bufferSize; i++) {
      data[i] = Math.random() * 2 - 1;
    }

    const noise = this.ctx.createBufferSource();
    noise.buffer = buffer;

    const filter = this.ctx.createBiquadFilter();
    filter.type = 'bandpass';
    filter.frequency.setValueAtTime(320, t);
    filter.Q.setValueAtTime(1.2, t);

    const noiseGain = this.ctx.createGain();
    noiseGain.gain.setValueAtTime(0.04, t);
    noiseGain.gain.exponentialRampToValueAtTime(0.001, t + duration - 0.01);

    noise.connect(filter);
    filter.connect(noiseGain);
    noiseGain.connect(this.ctx.destination);

    noise.start(t);
    noise.stop(t + duration);
  }

  // --- BUTTON CLICK CHIRP ---
  playClick() {
    this.resume();
    if (!this.ctx) return;

    const t = this.ctx.currentTime;

    // Sharp high-to-low chirp — punchy and clearly audible
    const osc = this.ctx.createOscillator();
    const gain = this.ctx.createGain();
    osc.type = 'square';
    osc.frequency.setValueAtTime(600, t);
    osc.frequency.exponentialRampToValueAtTime(100, t + 0.06);
    gain.gain.setValueAtTime(0.4, t);
    gain.gain.exponentialRampToValueAtTime(0.001, t + 0.06);
    osc.connect(gain);
    gain.connect(this.ctx.destination);
    osc.start(t);
    osc.stop(t + 0.06);

    // Tiny noise tick for crispness
    const bufSize = Math.floor(this.ctx.sampleRate * 0.015);
    const buf = this.ctx.createBuffer(1, bufSize, this.ctx.sampleRate);
    const data = buf.getChannelData(0);
    for (let i = 0; i < bufSize; i++) data[i] = Math.random() * 2 - 1;
    const noise = this.ctx.createBufferSource();
    noise.buffer = buf;
    const tickGain = this.ctx.createGain();
    tickGain.gain.setValueAtTime(0.25, t);
    tickGain.gain.exponentialRampToValueAtTime(0.001, t + 0.015);
    noise.connect(tickGain);
    tickGain.connect(this.ctx.destination);
    noise.start(t);
    noise.stop(t + 0.015);
  }

  // --- ARPEGGIO ---
  playArpeggio(notes, noteDur, volume) {
    this.resume();
    if (!this.ctx) return;

    const t = this.ctx.currentTime;

    notes.forEach((freq, idx) => {
      const noteStart = t + idx * noteDur;
      const osc = this.ctx.createOscillator();
      const gain = this.ctx.createGain();

      osc.type = 'sine';
      osc.frequency.setValueAtTime(freq, noteStart);

      // Bell envelope (ramp up quickly, then ramp down)
      gain.gain.setValueAtTime(0.001, noteStart);
      gain.gain.linearRampToValueAtTime(volume, noteStart + 0.02);
      gain.gain.exponentialRampToValueAtTime(0.001, noteStart + noteDur);

      osc.connect(gain);
      gain.connect(this.ctx.destination);

      osc.start(noteStart);
      osc.stop(noteStart + noteDur);
    });
  }

  playLevelUp() {
    this.playArpeggio([523, 659, 784, 1047], 0.10, 0.25);
  }

  playWin() {
    if (!this.winPlayed) {
      this.playArpeggio([523, 659, 784, 1047, 1319, 1568], 0.13, 0.3);
      this.winPlayed = true;
    }
  }

  playOver() {
    if (!this.overPlayed) {
      this.playArpeggio([440, 370, 294, 220], 0.16, 0.3);
      this.overPlayed = true;
    }
  }

  resetOneshots() {
    this.winPlayed = false;
    this.overPlayed = false;
  }
}

// Global sound manager instance
try {
  const sfx = new SoundManager();
  window.sfx = sfx;
} catch (err) {
  const errDiv = document.createElement('div');
  errDiv.style.position = 'fixed';
  errDiv.style.top = '10px';
  errDiv.style.left = '10px';
  errDiv.style.right = '10px';
  errDiv.style.backgroundColor = 'rgba(200, 40, 50, 0.95)';
  errDiv.style.color = '#ffffff';
  errDiv.style.padding = '15px';
  errDiv.style.border = '2px solid #ff3c3c';
  errDiv.style.borderRadius = '5px';
  errDiv.style.zIndex = '99999';
  errDiv.style.fontFamily = 'monospace';
  errDiv.style.fontSize = '14px';
  errDiv.style.whiteSpace = 'pre-wrap';
  errDiv.innerText = 'Audio Init Error:\n' + err.message + '\n\nStack:\n' + err.stack;
  document.body.appendChild(errDiv);
}

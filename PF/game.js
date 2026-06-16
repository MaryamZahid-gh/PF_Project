// --- CONFIGURATION ---
const sfx = window.sfx;
const WINDOW_WIDTH  = 900;
const WINDOW_HEIGHT = 800;
const FPS = 60;


// --- COLOR PALETTE (TERRA FIGHTER THEME) ---
const COLOR_BG_DARK = "rgb(20, 25, 22)";
const COLOR_BG_LIGHT = "rgb(35, 45, 40)";
const COLOR_GOLD = "rgb(245, 180, 45)";
const COLOR_GOLD_BRIGHT = "rgb(255, 200, 50)";
const COLOR_BRONZE = "rgb(110, 85, 60)";
const COLOR_CRIMSON = "rgb(200, 40, 50)";
const COLOR_RED_GLOW = "rgb(255, 60, 60)";
const COLOR_TEXT_LIGHT = "rgb(240, 245, 245)";
const COLOR_TEXT_MUTED = "rgb(140, 160, 155)";
const COLOR_PORTAL = "rgb(0, 220, 255)";
const COLOR_LASER = "rgb(0, 255, 220)";

// --- HELPERS ---
function randomRange(min, max) {
  return Math.random() * (max - min) + min;
}

function randomInt(min, max) {
  return Math.floor(Math.random() * (max - min + 1)) + min;
}

// --- PARTICLE SYSTEM ---
class ParticleSystem {
  constructor(count = 150) {
    this.particles = [];
    for (let i = 0; i < count; i++) {
      this.particles.push(this.createParticle(true));
    }
  }

  createParticle(randomY = false) {
    return {
      x: randomRange(0, WINDOW_WIDTH),
      y: randomY ? randomRange(0, WINDOW_HEIGHT) : -10,
      vx: randomRange(-1.5, -0.5), // Blows left
      vy: randomRange(1.0, 2.5),    // Blows down
      size: randomInt(1, 3),
      color: `rgb(${randomInt(130, 200)}, ${randomInt(100, 160)}, ${randomInt(70, 120)})`,
      alpha: randomRange(0.15, 0.6)
    };
  }

  update() {
    for (let p of this.particles) {
      p.x += p.vx;
      p.y += p.vy;
      if (p.x < -10 || p.y > WINDOW_HEIGHT + 10) {
        Object.assign(p, this.createParticle(false));
        p.x = randomRange(0, WINDOW_WIDTH + 100);
      }
    }
  }

  draw(ctx) {
    for (let p of this.particles) {
      ctx.save();
      ctx.globalAlpha = p.alpha;
      ctx.fillStyle = p.color;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }
  }
}

// --- SCREEN SHAKE ---
class ScreenShake {
  constructor() {
    this.duration = 0;
    this.intensity = 0;
  }

  trigger(duration, intensity) {
    this.duration = duration;
    this.intensity = intensity;
  }

  getOffset() {
    if (this.duration > 0) {
      this.duration--;
      const dx = randomInt(-this.intensity, this.intensity);
      const dy = randomInt(-this.intensity, this.intensity);
      return { dx, dy };
    }
    return { dx: 0, dy: 0 };
  }
}

// --- EXPLOSION PARTICLE EFFECT ---
class Explosion {
  constructor(x, y, color) {
    this.x = x;
    this.y = y;
    this.color = color;
    this.particles = [];
    for (let i = 0; i < 25; i++) {
      const angle = randomRange(0, Math.PI * 2);
      const speed = randomRange(2, 6);
      this.particles.push({
        px: x,
        py: y,
        vx: Math.cos(angle) * speed,
        vy: Math.sin(angle) * speed,
        life: randomInt(15, 30),
        maxLife: 30,
        size: randomInt(2, 5)
      });
    }
  }

  update() {
    for (let p of this.particles) {
      p.px += p.vx;
      p.py += p.vy;
      p.vx *= 0.95;
      p.vy *= 0.95;
      p.life--;
    }
    this.particles = this.particles.filter(p => p.life > 0);
  }

  draw(ctx) {
    for (let p of this.particles) {
      ctx.save();
      ctx.globalAlpha = p.life / p.maxLife;
      ctx.fillStyle = this.color;
      ctx.beginPath();
      ctx.arc(p.px, p.py, p.size, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }
  }
}

// --- PROGRAMMATIC GRAPHICAL DRAWERS ---
function drawWarriorSilhouette(ctx, xPos, yPos) {
  const skin = "rgb(230, 180, 130)";
  const armorDark = "rgb(50, 65, 58)";
  const armorLight = "rgb(100, 130, 115)";
  const pantsTeal = "rgb(30, 80, 65)";
  const bootsCol = "rgb(45, 55, 50)";
  const harnessCol = "rgb(80, 55, 25)";

  ctx.save();
  // Head
  ctx.fillStyle = skin;
  ctx.beginPath();
  ctx.arc(xPos, yPos, 25, 0, Math.PI * 2);
  ctx.fill();

  // Hair
  ctx.fillStyle = "rgb(20, 15, 10)";
  ctx.beginPath();
  ctx.moveTo(xPos - 25, yPos - 5);
  ctx.lineTo(xPos - 20, yPos - 25);
  ctx.lineTo(xPos, yPos - 30);
  ctx.lineTo(xPos + 20, yPos - 20);
  ctx.lineTo(xPos + 25, yPos);
  ctx.lineTo(xPos + 10, yPos - 15);
  ctx.closePath();
  ctx.fill();

  // Visor Glasses (drawn separately to avoid path connection artifacts)
  ctx.fillStyle = COLOR_LASER;
  ctx.beginPath();
  ctx.arc(xPos - 15, yPos + 5, 3, 0, Math.PI * 2);
  ctx.fill();
  ctx.beginPath();
  ctx.arc(xPos - 2, yPos + 5, 3, 0, Math.PI * 2);
  ctx.fill();

  // Chest / Armor Torso
  ctx.fillStyle = armorDark;
  ctx.beginPath();
  ctx.moveTo(xPos - 25, yPos + 25);
  ctx.lineTo(xPos + 25, yPos + 25);
  ctx.lineTo(xPos + 35, yPos + 60);
  ctx.lineTo(xPos + 25, yPos + 130);
  ctx.lineTo(xPos - 25, yPos + 130);
  ctx.lineTo(xPos - 35, yPos + 60);
  ctx.closePath();
  ctx.fill();

  // Tactical highlight
  ctx.strokeStyle = armorLight;
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.moveTo(xPos - 15, yPos + 25);
  ctx.lineTo(xPos + 15, yPos + 25);
  ctx.lineTo(xPos + 20, yPos + 80);
  ctx.lineTo(xPos, yPos + 120);
  ctx.lineTo(xPos - 20, yPos + 80);
  ctx.closePath();
  ctx.stroke();

  // Harness
  ctx.strokeStyle = harnessCol;
  ctx.lineWidth = 8;
  ctx.beginPath();
  ctx.moveTo(xPos - 35, yPos + 45);
  ctx.lineTo(xPos + 25, yPos + 130);
  ctx.stroke();
  ctx.beginPath();
  ctx.moveTo(xPos + 35, yPos + 45);
  ctx.lineTo(xPos - 25, yPos + 130);
  ctx.stroke();

  // Buckle
  ctx.fillStyle = COLOR_GOLD_BRIGHT;
  ctx.beginPath();
  ctx.arc(xPos, yPos + 85, 6, 0, Math.PI * 2);
  ctx.fill();

  // Shoulder pads (drawn separately to avoid path connection artifacts)
  ctx.fillStyle = COLOR_GOLD;
  ctx.beginPath();
  ctx.arc(xPos - 35, yPos + 35, 12, 0, Math.PI * 2);
  ctx.fill();
  ctx.beginPath();
  ctx.arc(xPos + 35, yPos + 35, 12, 0, Math.PI * 2);
  ctx.fill();

  // Pants
  ctx.fillStyle = pantsTeal;
  ctx.beginPath();
  ctx.moveTo(xPos - 25, yPos + 130);
  ctx.lineTo(xPos + 25, yPos + 130);
  ctx.lineTo(xPos + 30, yPos + 180);
  ctx.lineTo(xPos + 22, yPos + 310);
  ctx.lineTo(xPos + 5, yPos + 310);
  ctx.lineTo(xPos, yPos + 200);
  ctx.lineTo(xPos - 5, yPos + 310);
  ctx.lineTo(xPos - 22, yPos + 310);
  ctx.lineTo(xPos - 30, yPos + 180);
  ctx.closePath();
  ctx.fill();

  // Belt gold stripe
  ctx.strokeStyle = COLOR_GOLD;
  ctx.lineWidth = 6;
  ctx.beginPath();
  ctx.moveTo(xPos - 28, yPos + 135);
  ctx.lineTo(xPos + 28, yPos + 135);
  ctx.stroke();

  // Boots
  ctx.fillStyle = bootsCol;
  ctx.beginPath();
  ctx.moveTo(xPos - 24, yPos + 310);
  ctx.lineTo(xPos - 4, yPos + 310);
  ctx.lineTo(xPos - 2, yPos + 360);
  ctx.lineTo(xPos - 30, yPos + 360);
  ctx.closePath();
  ctx.fill();

  ctx.strokeStyle = COLOR_GOLD;
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.moveTo(xPos - 24, yPos + 325);
  ctx.lineTo(xPos - 3, yPos + 325);
  ctx.stroke();

  ctx.fillStyle = bootsCol;
  ctx.beginPath();
  ctx.moveTo(xPos + 4, yPos + 310);
  ctx.lineTo(xPos + 24, yPos + 310);
  ctx.lineTo(xPos + 30, yPos + 360);
  ctx.lineTo(xPos + 2, yPos + 360);
  ctx.closePath();
  ctx.fill();

  ctx.beginPath();
  ctx.moveTo(xPos + 4, yPos + 325);
  ctx.lineTo(xPos + 25, yPos + 325);
  ctx.stroke();

  // Arms
  ctx.strokeStyle = armorDark;
  ctx.lineWidth = 14;
  ctx.lineCap = 'round';
  ctx.beginPath();
  ctx.moveTo(xPos - 35, yPos + 45);
  ctx.lineTo(xPos - 75, yPos + 70);
  ctx.stroke();

  ctx.strokeStyle = skin;
  ctx.lineWidth = 12;
  ctx.beginPath();
  ctx.moveTo(xPos - 75, yPos + 70);
  ctx.lineTo(xPos - 95, yPos + 110);
  ctx.stroke();

  ctx.strokeStyle = armorDark;
  ctx.lineWidth = 14;
  ctx.beginPath();
  ctx.moveTo(xPos + 35, yPos + 45);
  ctx.lineTo(xPos + 65, yPos + 90);
  ctx.stroke();

  ctx.strokeStyle = skin;
  ctx.lineWidth = 12;
  ctx.beginPath();
  ctx.moveTo(xPos + 65, yPos + 90);
  ctx.lineTo(xPos + 80, yPos + 130);
  ctx.stroke();

  ctx.strokeStyle = COLOR_GOLD;
  ctx.lineWidth = 6;
  ctx.beginPath();
  ctx.moveTo(xPos + 70, yPos + 110);
  ctx.lineTo(xPos + 85, yPos + 160);
  ctx.stroke();

  // Weapon
  const gunX = xPos - 95;
  const gunY = yPos + 110;
  ctx.fillStyle = "rgb(50, 50, 50)";
  ctx.fillRect(gunX - 10, gunY - 5, 12, 18);
  ctx.fillRect(gunX - 35, gunY - 10, 30, 10);

  ctx.fillStyle = COLOR_LASER;
  ctx.beginPath();
  ctx.arc(gunX - 35, gunY - 5, 4, 0, Math.PI * 2);
  ctx.fill();

  ctx.strokeStyle = COLOR_LASER;
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.moveTo(gunX - 35, gunY - 5);
  ctx.lineTo(gunX - 80, gunY - 5);
  ctx.stroke();

  ctx.restore();
}

// --- ENTITIES ---

class Player {
  constructor(col, row) {
    this.x = col * 14.0;
    this.y = row * 14.0;
    this.visX = this.x;
    this.visY = this.y;
    this.hitCooldown = 0;
    this.facing = 'w';
    this.dashCooldown = 0;
  }

  update() {
    this.visX += (this.x - this.visX) * 0.25;
    this.visY += (this.y - this.visY) * 0.25;
    if (this.hitCooldown > 0) this.hitCooldown--;
    if (this.dashCooldown > 0) this.dashCooldown--;
  }

  draw(ctx, offsetX, offsetY) {
    const x = offsetX + this.visX + 7;
    const y = offsetY + this.visY + 7;

    const skin = "rgb(210, 150, 110)";
    let armorDark = "rgb(40, 50, 45)";
    const armorLight = "rgb(80, 100, 90)";
    const pantsTeal = "rgb(30, 60, 50)";
    let goldColor = COLOR_GOLD;

    if (this.hitCooldown % 6 < 3 && this.hitCooldown > 0) {
      goldColor = COLOR_RED_GLOW;
      armorDark = "rgb(80, 30, 30)"; // Flash red
    }

    ctx.save();

    // Step animation based on movement
    const isMoving = Math.abs(this.x - this.visX) > 1 || Math.abs(this.y - this.visY) > 1;
    const step = isMoving ? Math.sin(Date.now() * 0.01) * 4 : 0;

    // Legs
    ctx.fillStyle = pantsTeal;
    ctx.fillRect(Math.floor(x - 5), Math.floor(y + 2 + step), 4, 10);
    ctx.fillRect(Math.floor(x + 1), Math.floor(y + 2 - step), 4, 10);

    // Torso / Vest
    ctx.fillStyle = armorDark;
    ctx.beginPath();
    ctx.moveTo(x - 7, y - 8);
    ctx.lineTo(x + 7, y - 8);
    ctx.lineTo(x + 5, y + 4);
    ctx.lineTo(x - 5, y + 4);
    ctx.closePath();
    ctx.fill();

    ctx.fillStyle = armorLight;
    ctx.fillRect(Math.floor(x - 5), Math.floor(y - 6), 10, 8);

    ctx.strokeStyle = goldColor;
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(x - 4, y - 2);
    ctx.lineTo(x + 4, y - 2);
    ctx.stroke();

    // Shoulders (drawn separately to avoid path connection artifacts)
    ctx.fillStyle = goldColor;
    ctx.beginPath();
    ctx.arc(x - 7, y - 6, 4, 0, Math.PI * 2);
    ctx.fill();
    ctx.beginPath();
    ctx.arc(x + 7, y - 6, 4, 0, Math.PI * 2);
    ctx.fill();

    // Head
    ctx.fillStyle = skin;
    ctx.beginPath();
    ctx.arc(x, y - 12, 6, 0, Math.PI * 2);
    ctx.fill();

    // Hair
    ctx.strokeStyle = "rgb(20, 15, 10)";
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.arc(x, y - 12, 6, Math.PI, 0, false);
    ctx.stroke();

    // Glasses
    ctx.fillStyle = COLOR_LASER;
    if (this.facing === 's') {
      ctx.fillRect(x - 3, y - 14, 6, 2);
    } else if (this.facing === 'a') {
      ctx.beginPath();
      ctx.arc(x - 4, y - 12, 2, 0, Math.PI * 2);
      ctx.fill();
    } else if (this.facing === 'd') {
      ctx.beginPath();
      ctx.arc(x + 4, y - 12, 2, 0, Math.PI * 2);
      ctx.fill();
    }

    // Gun
    ctx.strokeStyle = "rgb(50, 50, 50)";
    ctx.lineWidth = 2;
    ctx.fillStyle = goldColor;
    if (this.facing === 'w') {
      ctx.beginPath(); ctx.moveTo(x + 5, y - 2); ctx.lineTo(x + 5, y - 12); ctx.stroke();
      ctx.beginPath(); ctx.arc(x + 5, y - 12, 2, 0, Math.PI * 2); ctx.fill();
    } else if (this.facing === 's') {
      ctx.beginPath(); ctx.moveTo(x + 5, y - 2); ctx.lineTo(x + 5, y + 8); ctx.stroke();
      ctx.beginPath(); ctx.arc(x + 5, y + 8, 2, 0, Math.PI * 2); ctx.fill();
    } else if (this.facing === 'a') {
      ctx.beginPath(); ctx.moveTo(x - 2, y); ctx.lineTo(x - 12, y); ctx.stroke();
      ctx.beginPath(); ctx.arc(x - 12, y, 2, 0, Math.PI * 2); ctx.fill();
    } else if (this.facing === 'd') {
      ctx.beginPath(); ctx.moveTo(x + 2, y); ctx.lineTo(x + 12, y); ctx.stroke();
      ctx.beginPath(); ctx.arc(x + 12, y, 2, 0, Math.PI * 2); ctx.fill();
    }

    ctx.restore();
  }
}

class Robot {
  constructor(x, y) {
    this.x = x;
    this.y = y;
    this.visX = x;
    this.visY = y;
    this.fireCooldown = randomInt(30, 60);
  }

  update() {
    this.visX += (this.x - this.visX) * 0.3;
    this.visY += (this.y - this.visY) * 0.3;
    if (this.fireCooldown > 0) this.fireCooldown--;
  }

  draw(ctx, offsetX, offsetY) {
    const x = offsetX + this.visX + 7;
    const y = offsetY + this.visY + 7;

    const armor = "rgb(30, 40, 35)";
    const accent = COLOR_LASER;

    ctx.save();
    // Legs
    const step = Math.sin(Date.now() * 0.015 + x) * 3;
    ctx.strokeStyle = armor;
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(x - 4, y + 2); ctx.lineTo(x - 6, y + 10 - step);
    ctx.moveTo(x + 4, y + 2); ctx.lineTo(x + 6, y + 10 + step);
    ctx.stroke();

    // Torso
    ctx.fillStyle = armor;
    ctx.beginPath();
    ctx.moveTo(x - 8, y - 6);
    ctx.lineTo(x + 8, y - 6);
    ctx.lineTo(x + 6, y + 4);
    ctx.lineTo(x - 6, y + 4);
    ctx.closePath();
    ctx.fill();

    ctx.strokeStyle = accent;
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(x - 4, y - 2);
    ctx.lineTo(x + 4, y - 2);
    ctx.stroke();

    // Shoulder pads
    ctx.fillStyle = "rgb(50, 60, 55)";
    ctx.beginPath();
    ctx.moveTo(x - 12, y - 8); ctx.lineTo(x - 6, y - 10); ctx.lineTo(x - 6, y - 4);
    ctx.closePath();
    ctx.fill();
    ctx.beginPath();
    ctx.moveTo(x + 12, y - 8); ctx.lineTo(x + 6, y - 10); ctx.lineTo(x + 6, y - 4);
    ctx.closePath();
    ctx.fill();

    // Head mask
    ctx.fillStyle = "rgb(20, 20, 20)";
    ctx.beginPath();
    ctx.moveTo(x - 5, y - 14);
    ctx.lineTo(x + 5, y - 14);
    ctx.lineTo(x, y - 6);
    ctx.closePath();
    ctx.fill();

    ctx.fillStyle = accent;
    ctx.beginPath();
    ctx.arc(x, y - 11, 2, 0, Math.PI * 2);
    ctx.fill();

    ctx.restore();
  }
}

class EliteRobot {
  constructor(x, y) {
    this.x = x;
    this.y = y;
    this.visX = x;
    this.visY = y;
    this.fireCooldown = randomInt(60, 120);
  }

  update() {
    this.visX += (this.x - this.visX) * 0.25;
    this.visY += (this.y - this.visY) * 0.25;
    if (this.fireCooldown > 0) this.fireCooldown--;
  }

  draw(ctx, offsetX, offsetY) {
    const x = offsetX + this.visX + 7;
    const y = offsetY + this.visY + 7;

    const steel = "rgb(30, 38, 50)";
    const steelHi = "rgb(60, 75, 95)";
    const red = COLOR_RED_GLOW;

    ctx.save();
    const step = Math.sin(Date.now() * 0.01 + x) * 2;

    // Legs
    ctx.fillStyle = steel;
    ctx.fillRect(Math.floor(x - 5), Math.floor(y + 5 - step), 4, 8);
    ctx.fillRect(Math.floor(x + 1), Math.floor(y + 5 + step), 4, 8);

    ctx.fillStyle = COLOR_GOLD;
    ctx.fillRect(Math.floor(x - 6), Math.floor(y + 12 - step), 6, 2);
    ctx.fillRect(Math.floor(x + 1), Math.floor(y + 12 + step), 6, 2);

    // Torso
    ctx.fillStyle = steelHi;
    ctx.beginPath();
    ctx.moveTo(x - 8, y - 8);
    ctx.lineTo(x + 8, y - 8);
    ctx.lineTo(x + 6, y + 6);
    ctx.lineTo(x - 6, y + 6);
    ctx.closePath();
    ctx.fill();

    ctx.strokeStyle = COLOR_GOLD;
    ctx.lineWidth = 1;
    ctx.stroke();

    // Pulse core
    const pulse = Math.sin(Date.now() * 0.007) * 1;
    ctx.fillStyle = red;
    ctx.beginPath();
    ctx.arc(x, y, 2 + pulse, 0, Math.PI * 2);
    ctx.fill();

    // Shoulder guns
    ctx.fillStyle = steel;
    ctx.fillRect(Math.floor(x - 12), Math.floor(y - 8), 5, 7);
    ctx.fillRect(Math.floor(x + 7), Math.floor(y - 8), 5, 7);

    ctx.strokeStyle = red;
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(x - 12, y - 2); ctx.lineTo(x - 14, y - 2);
    ctx.moveTo(x + 12, y - 2); ctx.lineTo(x + 14, y - 2);
    ctx.stroke();

    // Helmet
    ctx.fillStyle = steel;
    ctx.fillRect(Math.floor(x - 6), Math.floor(y - 18), 12, 11);
    ctx.strokeStyle = COLOR_GOLD;
    ctx.strokeRect(Math.floor(x - 6), Math.floor(y - 18), 12, 11);

    ctx.fillStyle = red;
    ctx.fillRect(Math.floor(x - 4), Math.floor(y - 14), 8, 3);

    // Antenna
    ctx.strokeStyle = steelHi;
    ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(x, y - 18); ctx.lineTo(x, y - 23); ctx.stroke();
    ctx.fillStyle = red;
    ctx.beginPath(); ctx.arc(x, y - 23, 2, 0, Math.PI * 2); ctx.fill();

    ctx.restore();
  }
}

class Soloman {
  constructor(x, y) {
    this.x = x;
    this.y = y;
    this.visX = x;
    this.visY = y;
    this.fireCooldown = randomInt(40, 90);
    this.phase = 1;
  }

  update() {
    this.visX += (this.x - this.visX) * 0.2;
    this.visY += (this.y - this.visY) * 0.2;
    if (this.fireCooldown > 0) this.fireCooldown--;
  }

  draw(ctx, offsetX, offsetY) {
    const x = offsetX + this.visX + 7;
    const y = offsetY + this.visY + 7;

    const isPhase2 = this.phase === 2;

    const armorBase = isPhase2 ? "rgb(10, 5, 5)" : "rgb(20, 25, 30)";
    const armorPlate = isPhase2 ? "rgb(100, 30, 30)" : "rgb(70, 80, 75)";
    const goldColor = isPhase2 ? "rgb(255, 100, 50)" : COLOR_GOLD_BRIGHT;
    const energyColor = isPhase2 ? "rgb(255, 50, 50)" : COLOR_PORTAL;
    const capeColor = isPhase2 ? "rgb(80, 10, 10)" : "rgb(40, 10, 10)";

    ctx.save();

    // Cape Sway
    const capeSway = Math.sin(Date.now() * 0.003 * (isPhase2 ? 2 : 1)) * 5;
    ctx.fillStyle = capeColor;
    ctx.beginPath();
    ctx.moveTo(x - 18, y - 6);
    ctx.lineTo(x + 18, y - 6);
    ctx.lineTo(x + 25 + capeSway, y + 30);
    ctx.lineTo(x - 25 + capeSway, y + 30);
    ctx.closePath();
    ctx.fill();

    // Shoulders
    ctx.fillStyle = armorBase;
    ctx.beginPath();
    ctx.moveTo(x - 16, y - 12); ctx.lineTo(x - 22, y - 18); ctx.lineTo(x - 12, y - 18);
    ctx.closePath();
    ctx.fill();
    ctx.beginPath();
    ctx.moveTo(x + 16, y - 12); ctx.lineTo(x + 22, y - 18); ctx.lineTo(x + 12, y - 18);
    ctx.closePath();
    ctx.fill();

    // Heavy legs
    const step = Math.sin(Date.now() * 0.01) * 4;
    ctx.fillStyle = armorBase;
    ctx.fillRect(Math.floor(x - 12), Math.floor(y + 6 - step), 10, 16);
    ctx.fillRect(Math.floor(x + 2), Math.floor(y + 6 + step), 10, 16);

    // Torso Shield
    ctx.fillStyle = armorPlate;
    ctx.beginPath();
    ctx.moveTo(x - 18, y - 14);
    ctx.lineTo(x + 18, y - 14);
    ctx.lineTo(x + 12, y + 10);
    ctx.lineTo(x - 12, y + 10);
    ctx.closePath();
    ctx.fill();

    ctx.strokeStyle = goldColor;
    ctx.lineWidth = 3;
    ctx.stroke();

    // Pulse core
    const coreRadius = isPhase2 ? 5 + Math.sin(Date.now() * 0.01) * 2 : 4;
    ctx.fillStyle = energyColor;
    ctx.beginPath();
    ctx.arc(x, y - 4, coreRadius, 0, Math.PI * 2);
    ctx.fill();

    // Horned helmet
    ctx.fillStyle = armorPlate;
    ctx.beginPath();
    ctx.moveTo(x - 8, y - 22);
    ctx.lineTo(x + 8, y - 22);
    ctx.lineTo(x, y - 12);
    ctx.closePath();
    ctx.fill();

    ctx.strokeStyle = goldColor;
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(x - 8, y - 22); ctx.lineTo(x - 14, y - 30);
    ctx.moveTo(x + 8, y - 22); ctx.lineTo(x + 14, y - 30);
    ctx.stroke();

    // Double staff weapon
    const spin = Date.now() * 0.01;
    const wx1 = x + Math.cos(spin) * 20;
    const wy1 = y + Math.sin(spin) * 20;
    const wx2 = x - Math.cos(spin) * 20;
    const wy2 = y - Math.sin(spin) * 20;

    ctx.strokeStyle = goldColor;
    ctx.lineWidth = 3;
    ctx.beginPath(); ctx.moveTo(wx1, wy1); ctx.lineTo(wx2, wy2); ctx.stroke();

    ctx.fillStyle = energyColor;
    ctx.beginPath(); ctx.arc(wx1, wy1, 4, 0, Math.PI * 2); ctx.fill();
    ctx.beginPath(); ctx.arc(wx2, wy2, 4, 0, Math.PI * 2); ctx.fill();

    ctx.restore();
  }
}

class Laser {
  constructor(x, y, dir) {
    this.x = x;
    this.y = y;
    this.visX = x;
    this.visY = y;
    this.dir = dir;
    this.speed = 25.0;
  }

  update() {
    if (this.dir === 'w') this.y -= this.speed;
    else if (this.dir === 's') this.y += this.speed;
    else if (this.dir === 'a') this.x -= this.speed;
    else if (this.dir === 'd') this.x += this.speed;

    this.visX = this.x;
    this.visY = this.y;
  }

  draw(ctx, offsetX, offsetY) {
    const x = offsetX + this.visX + 7;
    const y = offsetY + this.visY + 7;

    ctx.save();
    ctx.fillStyle = "#ffffff";
    ctx.beginPath(); ctx.arc(x, y, 3, 0, Math.PI * 2); ctx.fill();

    ctx.strokeStyle = COLOR_LASER;
    ctx.lineWidth = 4;
    const trail = 15;
    ctx.beginPath();
    ctx.moveTo(x, y);
    if (this.dir === 'w') ctx.lineTo(x, y + trail);
    else if (this.dir === 's') ctx.lineTo(x, y - trail);
    else if (this.dir === 'a') ctx.lineTo(x + trail, y);
    else if (this.dir === 'd') ctx.lineTo(x - trail, y);
    ctx.stroke();
    ctx.restore();
  }
}

class EnemyLaser {
  constructor(x, y, dir, isLittle = false) {
    this.x = x;
    this.y = y;
    this.visX = x;
    this.visY = y;
    this.dir = dir;
    this.speed = 12.0;
    this.isLittle = isLittle;
  }

  update() {
    const s = this.speed;
    if (this.dir === 'w') this.y -= s;
    else if (this.dir === 's') this.y += s;
    else if (this.dir === 'a') this.x -= s;
    else if (this.dir === 'd') this.x += s;
    else if (this.dir === 'nw') { this.x -= s * 0.707; this.y -= s * 0.707; }
    else if (this.dir === 'ne') { this.x += s * 0.707; this.y -= s * 0.707; }
    else if (this.dir === 'sw') { this.x -= s * 0.707; this.y += s * 0.707; }
    else if (this.dir === 'se') { this.x += s * 0.707; this.y += s * 0.707; }

    this.visX = this.x;
    this.visY = this.y;
  }

  draw(ctx, offsetX, offsetY) {
    const x = offsetX + this.visX + 7;
    const y = offsetY + this.visY + 7;

    ctx.save();
    ctx.fillStyle = COLOR_CRIMSON;
    ctx.beginPath(); ctx.arc(x, y, 4, 0, Math.PI * 2); ctx.fill();

    ctx.strokeStyle = COLOR_CRIMSON;
    ctx.lineWidth = 4;
    const trail = 15;
    ctx.beginPath();
    ctx.moveTo(x, y);
    const h = trail * 0.707;

    if (this.dir === 'w') ctx.lineTo(x, y + trail);
    else if (this.dir === 's') ctx.lineTo(x, y - trail);
    else if (this.dir === 'a') ctx.lineTo(x + trail, y);
    else if (this.dir === 'd') ctx.lineTo(x - trail, y);
    else if (this.dir === 'nw') ctx.lineTo(x + h, y + h);
    else if (this.dir === 'ne') ctx.lineTo(x - h, y + h);
    else if (this.dir === 'sw') ctx.lineTo(x + h, y - h);
    else if (this.dir === 'se') ctx.lineTo(x - h, y - h);

    ctx.stroke();
    ctx.restore();
  }
}

// --- GAME LOGIC CONTAINER ---
class Game {
  constructor() {
    this.canvas = document.getElementById("game-canvas");
    this.ctx    = this.canvas.getContext("2d");

    // Fixed 900×800 — matches original main.py
    this.canvas.width  = WINDOW_WIDTH;
    this.canvas.height = WINDOW_HEIGHT;

    this.state = "MENU";
    this.playerName = "";
    this.level = 1;
    this.score = 0;
    this.lives = 3;
    this.littleLaserHits = 0;

    // Grid — 56 cols × 52 rows × 14px = 784×728
    this.rowsCount   = 52;
    this.colsCount   = 56;
    this.boardWidth  = this.colsCount * 14;   // 784
    this.boardHeight = this.rowsCount  * 14;  // 728
    this.boardX      = (WINDOW_WIDTH  - this.boardWidth)  / 2;  // 58
    this.boardY      = 10;

    // Effects
    this.particles    = new ParticleSystem(180);
    this.shake        = new ScreenShake();
    this.explosions   = [];
    this.scorchMarks  = [];
    this.hitStopTimer = 0;

    // Entities
    this.player      = null;
    this.robots      = [];
    this.eliteRobots = [];
    this.soloman     = null;
    this.laser       = null;
    this.extraLasers = [];
    this.enemyLasers = [];
    this.obstacles   = [];
    this.doorCol     = 0;

    // Timers
    this.secCounter     = 0;
    this.pendingRespawns = [];
    this.solomanLives   = 3;

    // Upgrades
    this.upgradeMultishot = false;
    this.upgradeSpeed     = 0;
    this.upgradeHealth    = 0;

    this.highscores = [];
    this.loadHighscores();

    // Mobile
    this.mobileMoveDir      = { up: false, down: false, left: false, right: false };
    this.mobileMoveInterval = null;

    this.setupUIListeners();
    this.setupKeyboardListeners();
    this.setupMobileListeners();
  }

  loadHighscores() {
    try {
      const saved = localStorage.getItem("mi_highscores");
      if (saved) {
        this.highscores = JSON.parse(saved);
      }
    } catch (e) {
      console.error(e);
    }
    while (this.highscores.length < 5) {
      this.highscores.push({ name: "Ares", score: 10 });
    }
    this.highscores.sort((a, b) => b.score - a.score);
  }

  saveHighscores() {
    if (!this.playerName.trim()) return;
    const name = this.playerName.replace(/\s+/g, "").substring(0, 12);
    
    let found = false;
    for (let i = 0; i < this.highscores.length; i++) {
      if (this.highscores[i].name === name) {
        found = true;
        if (this.score > this.highscores[i].score) {
          this.highscores[i].score = this.score;
        }
        break;
      }
    }
    if (!found) {
      this.highscores.push({ name, score: this.score });
    }

    this.highscores.sort((a, b) => b.score - a.score);
    this.highscores = this.highscores.slice(0, 10);

    try {
      localStorage.setItem("mi_highscores", JSON.stringify(this.highscores));
    } catch (e) {
      console.error(e);
    }
  }

  setupUIListeners() {
    // Buttons click
    document.getElementById("btn-start").addEventListener("click", () => {
      sfx.resume();
      sfx.playClick();
      this.changeState("NAME_ENTRY");
    });
    document.getElementById("btn-leaderboard").addEventListener("click", () => {
      sfx.resume();
      sfx.playClick();
      this.renderLeaderboard();
      this.changeState("LEADERBOARD");
    });
    document.getElementById("btn-brief").addEventListener("click", () => {
      sfx.resume();
      sfx.playClick();
      this.changeState("RULES");
    });
    document.getElementById("btn-abort").addEventListener("click", () => {
      sfx.playClick();
      window.close();
      // Fallback
      alert("Mission Aborted. Resetting sector...");
      location.reload();
    });

    document.getElementById("btn-commence").addEventListener("click", () => {
      sfx.playClick();
      this.submitName();
    });

    document.getElementById("btn-brief-close").addEventListener("click", () => {
      sfx.playClick();
      this.changeState("MENU");
    });
    document.getElementById("btn-leaderboard-close").addEventListener("click", () => {
      sfx.playClick();
      this.changeState("MENU");
    });
    document.getElementById("btn-victory-close").addEventListener("click", () => {
      sfx.playClick();
      this.changeState("MENU");
    });
    document.getElementById("btn-gameover-close").addEventListener("click", () => {
      sfx.playClick();
      this.changeState("MENU");
    });

    // Upgrade cards
    const cards = document.querySelectorAll(".shop-card");
    cards.forEach(card => {
      card.addEventListener("click", () => {
        sfx.playClick();
        const id = parseInt(card.getAttribute("data-upgrade"));
        this.applyShopUpgrade(id);
      });
    });

    document.getElementById("btn-shop-deploy").addEventListener("click", () => {
      sfx.playClick();
      this.leaveShop();
    });
  }

  setupKeyboardListeners() {
    window.addEventListener("keydown", (e) => {
      if (this.state === "NAME_ENTRY") {
        if (e.key === "Enter") {
          sfx.playClick();
          this.submitName();
        } else if (e.key === "Escape") {
          sfx.playClick();
          this.changeState("MENU");
        }
      } else if (this.state === "PLAYING") {
        if (e.key === "ArrowUp") this.handlePlayerMovement(0, -1);
        else if (e.key === "ArrowDown") this.handlePlayerMovement(0, 1);
        else if (e.key === "ArrowLeft") this.handlePlayerMovement(-1, 0);
        else if (e.key === "ArrowRight") this.handlePlayerMovement(1, 0);
        else if (e.key === " ") this.handlePlayerDash();
        else if (e.key === "w" || e.key === "W") this.handlePlayerFiring('w');
        else if (e.key === "s" || e.key === "S") this.handlePlayerFiring('s');
        else if (e.key === "a" || e.key === "A") this.handlePlayerFiring('a');
        else if (e.key === "d" || e.key === "D") this.handlePlayerFiring('d');
        else if (e.key === "Escape") {
          sfx.playClick();
          this.saveHighscores();
          this.changeState("MENU");
        }
      } else if (["RULES", "LEADERBOARD", "GAME_OVER", "YOU_WIN"].includes(this.state)) {
        if (e.key === "Escape" || e.key === "Enter") {
          sfx.playClick();
          this.changeState("MENU");
        }
      } else if (this.state === "UPGRADE_SHOP") {
        if (e.key === "Escape" || e.key === "Enter") {
          sfx.playClick();
          this.leaveShop();
        } else if (e.key === "1") {
          sfx.playClick();
          this.applyShopUpgrade(0);
        } else if (e.key === "2") {
          sfx.playClick();
          this.applyShopUpgrade(1);
        } else if (e.key === "3") {
          sfx.playClick();
          this.applyShopUpgrade(2);
        }
      }
    });
  }

  setupMobileListeners() {
    // Touch D-Pad
    const dpadBtns = document.querySelectorAll(".dpad-btn");
    dpadBtns.forEach(btn => {
      const dir = btn.getAttribute("data-dir");
      if (!dir) return;

      const triggerMove = () => {
        if (this.state !== "PLAYING") return;
        if (dir === 'up') this.handlePlayerMovement(0, -1);
        else if (dir === 'down') this.handlePlayerMovement(0, 1);
        else if (dir === 'left') this.handlePlayerMovement(-1, 0);
        else if (dir === 'right') this.handlePlayerMovement(1, 0);
      };

      btn.addEventListener("touchstart", (e) => {
        e.preventDefault();
        sfx.resume();
        triggerMove();
        this.mobileMoveDir[dir] = true;
        
        clearInterval(this.mobileMoveInterval);
        this.mobileMoveInterval = setInterval(() => {
          triggerMove();
        }, 150);
      });

      const clearMove = (e) => {
        e.preventDefault();
        this.mobileMoveDir[dir] = false;
        clearInterval(this.mobileMoveInterval);
      };

      btn.addEventListener("touchend", clearMove);
      btn.addEventListener("touchcancel", clearMove);
    });

    // Dash
    document.getElementById("touch-dash").addEventListener("touchstart", (e) => {
      e.preventDefault();
      if (this.state === "PLAYING") this.handlePlayerDash();
    });

    // Firing buttons
    const fireBtns = document.querySelectorAll(".fire-btn");
    fireBtns.forEach(btn => {
      const fireDir = btn.getAttribute("data-fire");
      btn.addEventListener("touchstart", (e) => {
        e.preventDefault();
        sfx.resume();
        if (this.state === "PLAYING") this.handlePlayerFiring(fireDir);
      });
    });
  }

  submitName() {
    const input = document.getElementById("player-name-input");
    const val = input.value.trim();
    if (val.length > 0 && /^[a-zA-Z0-9\-_]+$/.test(val)) {
      this.playerName = val;
      this.startNewGame();
    } else {
      alert("Invalid codename! Use letters, numbers, hyphens (-) or underscores (_).");
    }
  }

  changeState(newState) {
    this.state = newState;
    
    // Toggle HTML divs
    document.getElementById("menu-screen").classList.add("hidden");
    document.getElementById("name-screen").classList.add("hidden");
    document.getElementById("brief-screen").classList.add("hidden");
    document.getElementById("leaderboard-screen").classList.add("hidden");
    document.getElementById("shop-screen").classList.add("hidden");
    document.getElementById("levelup-screen").classList.add("hidden");
    document.getElementById("victory-screen").classList.add("hidden");
    document.getElementById("gameover-screen").classList.add("hidden");

    if (newState === "MENU") {
      document.getElementById("menu-screen").classList.remove("hidden");
    } else if (newState === "NAME_ENTRY") {
      document.getElementById("name-screen").classList.remove("hidden");
      document.getElementById("player-name-input").focus();
    } else if (newState === "RULES") {
      document.getElementById("brief-screen").classList.remove("hidden");
    } else if (newState === "LEADERBOARD") {
      document.getElementById("leaderboard-screen").classList.remove("hidden");
    } else if (newState === "UPGRADE_SHOP") {
      this.renderUpgradeShop();
      document.getElementById("shop-screen").classList.remove("hidden");
    } else if (newState === "LEVEL_UP") {
      document.getElementById("levelup-title-sector").innerText = `TRANSITING TO SECTOR 0${this.level}...`;
      document.getElementById("levelup-screen").classList.remove("hidden");
    } else if (newState === "YOU_WIN") {
      document.getElementById("victory-spy").innerText = this.playerName;
      document.getElementById("victory-score").innerText = this.score;
      document.getElementById("victory-screen").classList.remove("hidden");
    } else if (newState === "GAME_OVER") {
      document.getElementById("gameover-spy").innerText = this.playerName;
      document.getElementById("gameover-score").innerText = this.score;
      document.getElementById("gameover-sectors").innerText = Math.max(0, this.level - 1);
      document.getElementById("gameover-screen").classList.remove("hidden");
    }
  }

  renderLeaderboard() {
    this.loadHighscores();
    const tbody = document.getElementById("leaderboard-entries");
    tbody.innerHTML = "";
    this.highscores.slice(0, 10).forEach((entry, idx) => {
      const rowClass = idx === 0 ? "leaderboard-row-0" : (idx < 3 ? "leaderboard-row-1" : "leaderboard-row-other");
      tbody.innerHTML += `
        <tr class="${rowClass}">
          <td>0${idx + 1}</td>
          <td>${entry.name}</td>
          <td>${entry.score}</td>
        </tr>
      `;
    });
  }

  renderUpgradeShop() {
    document.getElementById("shop-sector-header").innerText = `SECTOR 0${this.level - 1} SECURED | INITIATING SECTOR 0${this.level}`;
    document.getElementById("shop-credits-txt").innerText = `AVAILABLE CREDITS: ${this.score}`;

    // multishot
    const msOwned = this.upgradeMultishot;
    const msAfford = this.score >= 8;
    const msCard = document.getElementById("shop-card-multishot");
    const msStatus = document.getElementById("shop-status-multishot");
    
    msCard.className = "shop-card";
    if (msOwned) {
      msCard.classList.add("maxed");
      msStatus.innerText = "EQUIPPED";
      msStatus.className = "shop-card-status equipped-txt";
    } else if (!msAfford) {
      msStatus.innerText = "LOCKED";
      msStatus.className = "shop-card-status locked-txt";
    } else {
      msCard.classList.add("affordable");
      msStatus.innerText = "AVAILABLE";
      msStatus.className = "shop-card-status available-txt";
    }

    // Speed
    const spOwned = this.upgradeSpeed >= 3;
    const spAfford = this.score >= 6;
    const spCard = document.getElementById("shop-card-speed");
    const spStatus = document.getElementById("shop-status-speed");

    spCard.className = "shop-card";
    if (spOwned) {
      spCard.classList.add("maxed");
      spStatus.innerText = "MAX UPGRADE";
      spStatus.className = "shop-card-status maxed-txt";
    } else if (!spAfford) {
      spStatus.innerText = `LEVEL ${this.upgradeSpeed}/3`;
      spStatus.className = "shop-card-status locked-txt";
    } else {
      spCard.classList.add("affordable");
      spStatus.innerText = `LEVEL ${this.upgradeSpeed}/3`;
      spStatus.className = "shop-card-status available-txt";
    }

    // Health
    const hpOwned = this.upgradeHealth >= 3;
    const hpAfford = this.score >= 10;
    const hpCard = document.getElementById("shop-card-health");
    const hpStatus = document.getElementById("shop-status-health");

    hpCard.className = "shop-card";
    if (hpOwned) {
      hpCard.classList.add("maxed");
      hpStatus.innerText = "MAX UPGRADE";
      hpStatus.className = "shop-card-status maxed-txt";
    } else if (!hpAfford) {
      hpStatus.innerText = `LEVEL ${this.upgradeHealth}/3`;
      hpStatus.className = "shop-card-status locked-txt";
    } else {
      hpCard.classList.add("affordable");
      hpStatus.innerText = `LEVEL ${this.upgradeHealth}/3`;
      hpStatus.className = "shop-card-status available-txt";
    }
  }

  applyShopUpgrade(idx) {
    if (idx === 0) { // multishot
      if (this.upgradeMultishot || this.score < 8) return;
      this.upgradeMultishot = true;
      this.score -= 8;
    } else if (idx === 1) { // speed
      if (this.upgradeSpeed >= 3 || this.score < 6) return;
      this.upgradeSpeed++;
      this.score -= 6;
    } else if (idx === 2) { // health
      if (this.upgradeHealth >= 3 || this.score < 10) return;
      this.upgradeHealth++;
      this.lives = Math.min(this.lives + 1, 6);
      this.score -= 10;
    }
    this.renderUpgradeShop();
  }

  leaveShop() {
    this.lives = Math.max(this.lives, 3); // restore to at least 3
    this.scorchMarks = [];
    this.changeState("LEVEL_UP");
    this.generateLevel();
    this.lastRobotMove = Date.now();
    this.lastSolomanMove = Date.now();
    
    // Quick 1.5s visual break
    setTimeout(() => {
      this.state = "PLAYING";
      this.secCounter = Date.now();
      document.getElementById("levelup-screen").classList.add("hidden");
    }, 1500);
  }

  startNewGame() {
    this.level = 1;
    this.score = 0;
    this.lives = 3;
    this.laser = null;
    this.extraLasers = [];
    this.enemyLasers = [];
    this.explosions = [];
    this.scorchMarks = [];
    this.hitStopTimer = 0;
    this.upgradeMultishot = false;
    this.upgradeSpeed = 0;
    this.upgradeHealth = 0;
    sfx.resetOneshots();
    this.generateLevel();
    this.changeState("PLAYING");
    this.secCounter = Date.now();
  }

  generateLevel() {
    this.player = new Player(Math.floor(this.colsCount / 2), this.rowsCount - 3);
    this.laser = null;
    this.extraLasers = [];
    this.enemyLasers = [];
    this.pendingRespawns = [];
    this.solomanLives = 3;

    // Door Portal at top
    this.doorCol = randomInt(2, this.colsCount - 6);

    // Create Obstacles (equal bands, matching main.py)
    this.obstacles = [];
    const width = 4 + this.level;
    let count = this.level <= 2 ? 4 + (this.level - 1) * 2 : 6 + (this.level - 2);

    const minRow = 6;
    const maxRow = this.rowsCount - 8;
    const bandH = Math.max(3, Math.floor((maxRow - minRow) / count));
    const GAP = 4;

    for (let b = 0; b < count; b++) {
      const bandStart = minRow + b * bandH;
      const bandEnd = Math.min(maxRow, bandStart + bandH - 1);
      
      for (let attempt = 0; attempt < 40; attempt++) {
        const randRow = randomInt(bandStart, Math.max(bandStart, bandEnd));
        const randCol = randomInt(3, this.colsCount - width - 3);

        let overlap = false;
        for (let [ox, oy, ow] of this.obstacles) {
          if (Math.abs(randRow - oy) <= 2) {
            if (!(randCol > ox + ow + GAP || randCol + width + GAP < ox)) {
              overlap = true;
              break;
            }
          }
        }
        if (!overlap) {
          this.obstacles.push([randCol, randRow, width]);
          break;
        }
      }
    }

    // Occupied tracker
    const occupied = new Set();
    const cellFree = (rx, ry) => {
      const key = `${rx},${ry}`;
      if (occupied.has(key)) return false;
      const cx = rx * 14.0 + 7;
      const cy = ry * 14.0 + 7;
      return !this.checkCellCollision(cx, cy, true);
    };

    // Enemy Counts
    let enemyCount = 3;
    let maxElites = 0;
    let hasSoloman = false;
    this.solomanLives = 0;

    if (this.level === 1) {
      enemyCount = 3;
    } else if (this.level === 2) {
      enemyCount = 4;
      maxElites = 1;
    } else if (this.level === 3) {
      enemyCount = 5;
      maxElites = 2;
    } else if (this.level === 4) {
      enemyCount = 5;
      maxElites = 2;
      hasSoloman = true;
      this.solomanLives = 1;
    } else { // >= 5
      enemyCount = 6;
      maxElites = 3;
      hasSoloman = true;
      this.solomanLives = 3;
    }

    this.robots = [];
    for (let i = 0; i < enemyCount * 20; i++) {
      if (this.robots.length >= enemyCount) break;
      const rx = randomInt(3, this.colsCount - 5);
      const ry = randomInt(3, this.rowsCount - 5);
      if (cellFree(rx, ry)) {
        this.robots.push(new Robot(rx * 14.0, ry * 14.0));
        occupied.add(`${rx},${ry}`);
      }
    }

    this.eliteRobots = [];
    for (let i = 0; i < 200; i++) {
      if (this.eliteRobots.length >= maxElites) break;
      const rx = randomInt(3, this.colsCount - 8);
      const ry = randomInt(3, this.rowsCount - 5);
      if (cellFree(rx, ry)) {
        this.eliteRobots.push(new EliteRobot(rx * 14.0, ry * 14.0));
        occupied.add(`${rx},${ry}`);
      }
    }

    this.soloman = null;
    if (hasSoloman) {
      for (let i = 0; i < 500; i++) {
        const sx = randomInt(3, this.colsCount - 5);
        const sy = randomInt(3, this.rowsCount - 5);
        if (cellFree(sx, sy)) {
          this.soloman = new Soloman(sx * 14.0, sy * 14.0);
          occupied.add(`${sx},${sy}`);
          break;
        }
      }
    }
  }

  levelUp() {
    this.level++;
    this.score += 5;
    this.laser = null;
    this.enemyLasers = [];
    this.saveHighscores();
    sfx.playLevelUp();

    if (this.level > 5) {
      this.changeState("YOU_WIN");
    } else {
      this.changeState("UPGRADE_SHOP");
    }
  }

  checkCellCollision(x, y, excludePlayer = false) {
    if (x < 21 || x >= this.boardWidth - 21 || y < 21 || y >= this.boardHeight - 21) {
      return true;
    }
    // Obstacles
    for (let [ox, oy, ow] of this.obstacles) {
      const oxPx = ox * 14;
      const oyPx = oy * 14;
      const owPx = ow * 14;
      const wallH = 28;
      if (oxPx - 12 <= x && x <= oxPx + owPx + 12 &&
          oyPx - 12 <= y && y <= oyPx + wallH + 12) {
        return true;
      }
    }
    if (!excludePlayer && this.player) {
      if (Math.abs(this.player.x - x) < 20 && Math.abs(this.player.y - y) < 20) {
        return true;
      }
    }
    return false;
  }

  checkPlayerCollisionAt(px, py) {
    const cx = px + 7;
    const cy = py + 7;
    if (cx < 21 || cx >= this.boardWidth - 21 || cy < 21 || cy >= this.boardHeight - 21) {
      return "WALL";
    }

    for (let [ox, oy, ow] of this.obstacles) {
      const oxPx = ox * 14;
      const oyPx = oy * 14;
      const owPx = ow * 14;
      const wallH = 28;
      if (oxPx - 12 <= cx && cx <= oxPx + owPx + 12 &&
          oyPx - 12 <= cy && cy <= oyPx + wallH + 12) {
        return "OBSTACLE";
      }
    }

    if (this.soloman) {
      if (Math.abs(this.soloman.x - px) < 25 && Math.abs(this.soloman.y - py) < 25) {
        return "SOLOMAN";
      }
    }
    for (let robot of this.robots) {
      if (Math.abs(robot.x - px) < 18 && Math.abs(robot.y - py) < 18) {
        return "ROBOT";
      }
    }
    for (let er of this.eliteRobots) {
      if (Math.abs(er.x - px) < 20 && Math.abs(er.y - py) < 20) {
        return "ELITE";
      }
    }
    return null;
  }

  triggerPlayerHit() {
    this.lives--;
    this.player.hitCooldown = 45;
    this.shake.trigger(20, 10);
    sfx.playHitPlayer();

    if (this.lives <= 0) {
      sfx.playOver();
      this.saveHighscores();
      this.changeState("GAME_OVER");
    }
  }

  handlePlayerMovement(dx, dy) {
    if (!this.player || this.state !== "PLAYING") return;
    const baseSpeed = 28.0;
    const speed = baseSpeed + this.upgradeSpeed * 8.0;
    const newPx = this.player.x + dx * speed;
    const newPy = this.player.y + dy * speed;

    if (dx > 0) this.player.facing = 'd';
    else if (dx < 0) this.player.facing = 'a';
    else if (dy > 0) this.player.facing = 's';
    else if (dy < 0) this.player.facing = 'w';

    const col = this.checkPlayerCollisionAt(newPx, newPy);
    if (col === null) {
      this.player.x = newPx;
      this.player.y = newPy;
      sfx.playMove();
    } else if (col === "WALL" || col === "OBSTACLE") {
      // blocked
    } else {
      if (this.player.hitCooldown === 0) {
        this.triggerPlayerHit();
      }
    }
  }

  handlePlayerDash() {
    if (!this.player || this.player.dashCooldown > 0 || this.state !== "PLAYING") return;

    let dx = 0, dy = 0;
    if (this.player.facing === 'w') dy = -1;
    else if (this.player.facing === 's') dy = 1;
    else if (this.player.facing === 'a') dx = -1;
    else if (this.player.facing === 'd') dx = 1;

    this.player.hitCooldown = 15;
    const speed = 28.0;

    for (let i = 0; i < 3; i++) {
      const newPx = this.player.x + dx * speed;
      const newPy = this.player.y + dy * speed;
      const col = this.checkPlayerCollisionAt(newPx, newPy);
      
      if (col === "WALL" || col === "OBSTACLE") {
        break;
      } else if (col !== null) {
        if (this.player.hitCooldown === 0) {
          this.triggerPlayerHit();
        }
        break;
      }
      this.player.x = newPx;
      this.player.y = newPy;
    }

    this.player.dashCooldown = 60;
    sfx.playMove();
  }

  handlePlayerFiring(fireDir) {
    if (!this.player || this.laser !== null || this.state !== "PLAYING") return;

    const px = this.player.x;
    const py = this.player.y - 14.0;
    this.player.facing = fireDir;
    this.laser = new Laser(px, py, fireDir);

    if (this.upgradeMultishot) {
      const offset = 14;
      if (fireDir === 'w' || fireDir === 's') {
        this.extraLasers.push(new Laser(px - offset, py, fireDir));
        this.extraLasers.push(new Laser(px + offset, py, fireDir));
      } else {
        this.extraLasers.push(new Laser(px, py - offset, fireDir));
        this.extraLasers.push(new Laser(px, py + offset, fireDir));
      }
    }
    sfx.playShoot();
  }

  updatePhysics() {
    if (this.hitStopTimer > 0) {
      this.hitStopTimer--;
      return;
    }

    this.particles.update();
    if (this.player) this.player.update();

    for (let exp of this.explosions) {
      exp.update();
    }
    this.explosions = this.explosions.filter(exp => exp.particles.length > 0);

    const now = Date.now();
    if (now - this.secCounter >= 10000) { // 10 seconds survival reward
      this.score += 1;
      this.secCounter = now;
    }

    // Respawns
    const nextPending = [];
    for (let spawn of this.pendingRespawns) {
      if (now >= spawn.time) {
        if (spawn.type === 'robot') {
          for (let a = 0; a < 200; a++) {
            const rx = randomInt(5, this.colsCount - 6);
            const ry = randomInt(5, this.rowsCount - 6);
            if (!this.checkCellCollision(rx * 14.0 + 7, ry * 14.0 + 7, true)) {
              this.robots.push(new Robot(rx * 14.0, ry * 14.0));
              break;
            }
          }
        } else if (spawn.type === 'soloman') {
          for (let a = 0; a < 200; a++) {
            const nsx = randomInt(5, this.colsCount - 6);
            const nsy = randomInt(5, this.rowsCount - 6);
            if (!this.checkCellCollision(nsx * 14.0 + 7, nsy * 14.0 + 7, true)) {
              this.soloman = new Soloman(nsx * 14.0, nsy * 14.0);
              break;
            }
          }
        } else if (spawn.type === 'elite') {
          for (let a = 0; a < 200; a++) {
            const rx = randomInt(5, this.colsCount - 8);
            const ry = randomInt(5, this.rowsCount - 6);
            if (!this.checkCellCollision(rx * 14.0 + 7, ry * 14.0 + 7, true)) {
              this.eliteRobots.push(new EliteRobot(rx * 14.0, ry * 14.0));
              break;
            }
          }
        }
      } else {
        nextPending.push(spawn);
      }
    }
    this.pendingRespawns = nextPending;

    // Check Sector Level Exit
    if (this.player.y <= 14.0 && Math.abs(this.player.x - (this.doorCol * 14 + 21)) < 28) {
      this.levelUp();
      return;
    }

    // Player Laser Update
    if (this.laser) {
      this.laser.update();
      const lx = this.laser.x;
      const ly = this.laser.y;
      let hitWall = false;

      if (lx <= 0 || lx >= this.boardWidth || ly <= 0 || ly >= this.boardHeight) {
        hitWall = true;
      } else {
        for (let [ox, oy, ow] of this.obstacles) {
          const oxPx = ox * 14;
          const oyPx = oy * 14;
          const owPx = ow * 14;
          if (oyPx - 7 <= ly && ly <= oyPx + 21 && oxPx <= lx && lx <= oxPx + owPx) {
            hitWall = true;
            break;
          }
        }
      }

      if (hitWall) {
        this.laser = null;
      } else {
        let consumed = false;

        // Check Robots
        let hitIdx = -1;
        for (let i = 0; i < this.robots.length; i++) {
          if (Math.abs(this.robots[i].x - lx) < 20 && Math.abs(this.robots[i].y - ly) < 20) {
            hitIdx = i;
            break;
          }
        }
        if (hitIdx !== -1) {
          const r = this.robots[hitIdx];
          this.score += 2;
          this.explosions.push(new Explosion(this.boardX + r.visX + 7, this.boardY + r.visY + 7, COLOR_GOLD_BRIGHT));
          this.scorchMarks.push([r.visX + 7, r.visY + 7, randomInt(8, 12)]);
          this.robots.splice(hitIdx, 1);
          this.hitStopTimer = 2;
          this.pendingRespawns.push({ type: 'robot', time: now + randomRange(4000, 5000) });
          this.laser = null;
          this.shake.trigger(10, 5);
          sfx.playHitEnemy();
          consumed = true;
        }

        // Check Solomon
        if (!consumed && this.soloman) {
          if (Math.abs(this.soloman.x - lx) < 30 && Math.abs(this.soloman.y - ly) < 30) {
            this.score += 5;
            this.explosions.push(new Explosion(this.boardX + this.soloman.visX + 7, this.boardY + this.soloman.visY + 7, COLOR_PORTAL));
            this.scorchMarks.push([this.soloman.visX + 7, this.soloman.visY + 7, randomInt(18, 25)]);
            this.solomanLives--;
            this.hitStopTimer = 6;
            this.soloman = null;
            if (this.solomanLives > 0) {
              this.pendingRespawns.push({ type: 'soloman', time: now + randomRange(4000, 5000) });
            }
            this.laser = null;
            this.shake.trigger(15, 8);
            sfx.playHitBoss();
            consumed = true;
          }
        }

        // Check Elites
        if (!consumed) {
          let eliteIdx = -1;
          for (let i = 0; i < this.eliteRobots.length; i++) {
            if (Math.abs(this.eliteRobots[i].x - lx) < 25 && Math.abs(this.eliteRobots[i].y - ly) < 25) {
              eliteIdx = i;
              break;
            }
          }
          if (eliteIdx !== -1) {
            const el = this.eliteRobots[eliteIdx];
            this.score += 4;
            this.explosions.push(new Explosion(this.boardX + el.visX + 7, this.boardY + el.visY + 7, COLOR_GOLD));
            this.scorchMarks.push([el.visX + 7, el.visY + 7, randomInt(14, 18)]);
            this.eliteRobots.splice(eliteIdx, 1);
            this.hitStopTimer = 4;
            this.pendingRespawns.push({ type: 'elite', time: now + randomRange(4000, 5000) });
            this.laser = null;
            this.shake.trigger(12, 6);
            sfx.playHitEnemy();
          }
        }
      }
    }

    // Extra lasers update
    const nextExtra = [];
    for (let el of this.extraLasers) {
      el.update();
      if (!(el.x <= 0 || el.x >= this.boardWidth || el.y <= 0 || el.y >= this.boardHeight)) {
        nextExtra.push(el);
      }
    }
    this.extraLasers = nextExtra;

    // Enemy lasers update
    const nextEnemyLasers = [];
    for (let el of this.enemyLasers) {
      el.update();
      let hitWall = false;
      const lx = el.x;
      const ly = el.y;

      if (lx <= 0 || lx >= this.boardWidth || ly <= 0 || ly >= this.boardHeight) {
        hitWall = true;
      } else {
        for (let [ox, oy, ow] of this.obstacles) {
          if (oy * 14 - 7 <= ly && ly <= oy * 14 + 21 && ox * 14 <= lx && lx <= ox * 14 + ow * 14) {
            hitWall = true;
            break;
          }
        }
      }

      if (!hitWall) {
        if (Math.abs(this.player.x - lx) < 20 && Math.abs(this.player.y - ly) < 20) {
          if (this.player.hitCooldown === 0) {
            if (el.isLittle) {
              this.littleLaserHits++;
              if (this.littleLaserHits >= 3) {
                this.triggerPlayerHit();
                this.littleLaserHits = 0;
              }
            } else {
              this.triggerPlayerHit();
            }
          }
          continue;
        }
        nextEnemyLasers.push(el);
      }
    }
    this.enemyLasers = nextEnemyLasers;

    // Boss Solomon AI
    if (this.soloman) {
      this.soloman.phase = this.solomanLives <= 1 ? 2 : 1;
      const bossSpeed = (0.60 + (this.level * 0.02)) * (this.soloman.phase === 2 ? 1.5 : 1.0);
      const diffX = this.player.x - this.soloman.x;
      const diffY = this.player.y - this.soloman.y;
      const dist = Math.hypot(diffX, diffY);

      if (dist > 0 && dist < 400) {
        const nx = diffX / dist;
        const ny = diffY / dist;
        const newSx = this.soloman.x + nx * bossSpeed;
        const newSy = this.soloman.y + ny * bossSpeed;

        if (!this.checkCellCollision(newSx + 7, newSy + 7, true)) {
          this.soloman.x = newSx;
          this.soloman.y = newSy;
        } else if (!this.checkCellCollision(this.soloman.x + 7, newSy + 7, true)) {
          this.soloman.y = newSy;
        } else if (!this.checkCellCollision(newSx + 7, this.soloman.y + 7, true)) {
          this.soloman.x = newSx;
        }

        if (this.soloman.fireCooldown === 0) {
          if (this.soloman.phase === 2) {
            // Circle wave
            const directions = ['w', 'a', 's', 'd', 'nw', 'ne', 'sw', 'se'];
            directions.forEach(dk => {
              this.enemyLasers.push(new EnemyLaser(this.soloman.x, this.soloman.y, dk));
            });
            this.soloman.fireCooldown = randomInt(30, 60);
            sfx.playShoot();
          } else {
            // Triple wave
            if (Math.abs(diffX) < 20) {
              const dir = diffY > 0 ? 's' : 'w';
              this.enemyLasers.push(new EnemyLaser(this.soloman.x, this.soloman.y, dir));
              this.enemyLasers.push(new EnemyLaser(this.soloman.x - 15, this.soloman.y, dir));
              this.enemyLasers.push(new EnemyLaser(this.soloman.x + 15, this.soloman.y, dir));
              this.soloman.fireCooldown = randomInt(40, 90);
              sfx.playShoot();
            } else if (Math.abs(diffY) < 20) {
              const dir = diffX > 0 ? 'd' : 'a';
              this.enemyLasers.push(new EnemyLaser(this.soloman.x, this.soloman.y, dir));
              this.enemyLasers.push(new EnemyLaser(this.soloman.x, this.soloman.y - 15, dir));
              this.enemyLasers.push(new EnemyLaser(this.soloman.x, this.soloman.y + 15, dir));
              this.soloman.fireCooldown = randomInt(40, 90);
              sfx.playShoot();
            }
          }
        }
      }

      if (Math.abs(this.soloman.x - this.player.x) < 20 && Math.abs(this.soloman.y - this.player.y) < 20) {
        if (this.player.hitCooldown === 0) this.triggerPlayerHit();
      }
      this.soloman.update();
    }

    // Robot Guardians AI
    const robotSpeed = 0.65 + this.level * 0.02;
    for (let robot of this.robots) {
      const diffX = this.player.x - robot.x;
      const diffY = this.player.y - robot.y;
      const dist = Math.hypot(diffX, diffY);

      if (dist > 0 && dist < 250) {
        const nx = diffX / dist;
        const ny = diffY / dist;
        const newRx = robot.x + nx * robotSpeed;
        const newRy = robot.y + ny * robotSpeed;

        if (!this.checkCellCollision(newRx + 7, newRy + 7, true)) {
          robot.x = newRx;
          robot.y = newRy;
        } else if (!this.checkCellCollision(robot.x + 7, newRy + 7, true)) {
          robot.y = newRy;
        } else if (!this.checkCellCollision(newRx + 7, robot.y + 7, true)) {
          robot.x = newRx;
        }
      }

      if (robot.fireCooldown === 0) {
        if (Math.abs(diffX) < 20) {
          this.enemyLasers.push(new EnemyLaser(robot.x, robot.y, diffY > 0 ? 's' : 'w', true));
          robot.fireCooldown = randomInt(30, 60);
          sfx.playShoot();
        } else if (Math.abs(diffY) < 20) {
          this.enemyLasers.push(new EnemyLaser(robot.x, robot.y, diffX > 0 ? 'd' : 'a', true));
          robot.fireCooldown = randomInt(30, 60);
          sfx.playShoot();
        }
      }

      if (Math.abs(robot.x - this.player.x) < 15 && Math.abs(robot.y - this.player.y) < 15) {
        if (this.player.hitCooldown === 0) this.triggerPlayerHit();
      }
      robot.update();
    }

    // Elite Robots AI
    const eliteSpeed = 0.55 + this.level * 0.01;
    for (let er of this.eliteRobots) {
      const diffX = this.player.x - er.x;
      const diffY = this.player.y - er.y;
      const dist = Math.hypot(diffX, diffY);

      if (dist > 0 && dist < 300) {
        const nx = diffX / dist;
        const ny = diffY / dist;
        const newErx = er.x + nx * eliteSpeed;
        const newEry = er.y + ny * eliteSpeed;

        if (!this.checkCellCollision(newErx + 10, newEry + 10, true)) {
          er.x = newErx;
          er.y = newEry;
        } else if (!this.checkCellCollision(er.x + 10, newEry + 10, true)) {
          er.y = newEry;
        } else if (!this.checkCellCollision(newErx + 10, er.y + 10, true)) {
          er.x = newErx;
        }
      }

      if (er.fireCooldown === 0) {
        if (Math.abs(diffX) < 20) {
          this.enemyLasers.push(new EnemyLaser(er.x, er.y, diffY > 0 ? 's' : 'w'));
          er.fireCooldown = randomInt(60, 120);
          sfx.playShoot();
        } else if (Math.abs(diffY) < 20) {
          this.enemyLasers.push(new EnemyLaser(er.x, er.y, diffX > 0 ? 'd' : 'a'));
          er.fireCooldown = randomInt(60, 120);
          sfx.playShoot();
        }
      }

      if (Math.abs(er.x - this.player.x) < 20 && Math.abs(er.y - this.player.y) < 20) {
        if (this.player.hitCooldown === 0) this.triggerPlayerHit();
      }
      er.update();
    }
  }

  draw() {
    // Clear at fixed 900×800
    this.ctx.fillStyle = COLOR_BG_DARK;
    this.ctx.fillRect(0, 0, WINDOW_WIDTH, WINDOW_HEIGHT);

    // Background dust particles
    this.particles.draw(this.ctx);

    if (this.state === "MENU") {
      // Warrior silhouette on the right side of the menu
      drawWarriorSilhouette(this.ctx, 615, 310);
      return;
    }

    if (this.state !== "PLAYING" && this.state !== "LEVEL_UP") return;

    // Board offset + screen shake (1:1 pixel, no scaling)
    const shakeOffset = this.shake.getOffset();
    const ox = this.boardX + shakeOffset.dx;
    const oy = this.boardY + shakeOffset.dy;
    const bw = this.boardWidth;
    const bh = this.boardHeight;
    const cell = 14;

    // Arena background grid
    this.ctx.fillStyle = "rgb(28, 32, 30)";
    this.ctx.fillRect(ox, oy, bw, bh);

    // Draw scorch marks
    this.ctx.fillStyle = "rgb(15, 18, 16)";
    this.ctx.save();
    for (let sm of this.scorchMarks) {
      this.ctx.beginPath();
      this.ctx.arc(ox + sm[0], oy + sm[1], sm[2], 0, Math.PI * 2);
      this.ctx.fill();
    }
    this.ctx.restore();

    // Grid lines
    this.ctx.strokeStyle = "rgb(38, 44, 40)";
    this.ctx.lineWidth = 1;
    for (let i = 1; i < this.colsCount; i++) {
      this.ctx.beginPath();
      this.ctx.moveTo(ox + i * cell, oy);
      this.ctx.lineTo(ox + i * cell, oy + bh);
      this.ctx.stroke();
    }
    for (let j = 1; j < this.rowsCount; j++) {
      this.ctx.beginPath();
      this.ctx.moveTo(ox, oy + j * cell);
      this.ctx.lineTo(ox + bw, oy + j * cell);
      this.ctx.stroke();
    }

    // Arena border
    this.ctx.strokeStyle = COLOR_BRONZE;
    this.ctx.lineWidth = 4;
    this.ctx.strokeRect(ox, oy, bw, bh);

    this.ctx.strokeStyle = COLOR_GOLD;
    this.ctx.lineWidth = 1;
    this.ctx.strokeRect(ox - 2, oy - 2, bw + 4, bh + 4);

    // Escape Portal
    const doorX = ox + this.doorCol * 14 + 21;
    const doorY = oy + 32;
    const animFrame = Math.floor(Date.now() / 100);

    this.ctx.save();
    this.ctx.strokeStyle = COLOR_PORTAL;
    this.ctx.lineWidth = 3;
    this.ctx.beginPath();
    this.ctx.arc(doorX, doorY, 30, 0, Math.PI * 2);
    this.ctx.stroke();

    for (let r = 10; r < 25; r += 4) {
      const rot = (animFrame * 0.15) * (r / 5);
      this.ctx.strokeStyle = COLOR_GOLD_BRIGHT;
      this.ctx.lineWidth = 1;
      this.ctx.beginPath();
      for (let i = 0; i < 5; i++) {
        const angle = rot + i * (Math.PI * 2 / 5);
        const px = doorX + Math.cos(angle) * r;
        const py = doorY + Math.sin(angle) * (r * 0.6);
        if (i === 0) this.ctx.moveTo(px, py);
        else this.ctx.lineTo(px, py);
      }
      this.ctx.closePath();
      this.ctx.stroke();
    }
    this.ctx.restore();

    // ── Brick Obstacles ── match reference image exactly
    for (let [bx, by, brickCols] of this.obstacles) {
      const wallX = ox + bx * 14;
      const wallY = oy + by * 14;
      const wallW = brickCols * 14;
      const wallH = 28;

      this.ctx.save();

      // 1. Drop shadow
      this.ctx.fillStyle = "rgba(0,0,0,0.45)";
      this.ctx.fillRect(wallX + 3, wallY + 3, wallW, wallH);

      // 2. Dark green base fill (matches reference)
      this.ctx.fillStyle = "rgb(38, 58, 44)";
      this.ctx.fillRect(wallX, wallY, wallW, wallH);

      // 3. Slightly lighter inner fill to give depth
      this.ctx.fillStyle = "rgb(48, 72, 55)";
      this.ctx.fillRect(wallX + 2, wallY + 2, wallW - 4, wallH - 4);

      // 4. Subtle horizontal mid-line (darker groove)
      this.ctx.strokeStyle = "rgba(20, 35, 25, 0.7)";
      this.ctx.lineWidth = 1.5;
      this.ctx.beginPath();
      this.ctx.moveTo(wallX + 4, wallY + wallH / 2);
      this.ctx.lineTo(wallX + wallW - 4, wallY + wallH / 2);
      this.ctx.stroke();

      // 5. Bright gold border rectangle (thick, matches reference)
      this.ctx.strokeStyle = COLOR_GOLD_BRIGHT;
      this.ctx.lineWidth = 2.5;
      this.ctx.strokeRect(wallX + 1, wallY + 1, wallW - 2, wallH - 2);

      // 6. Gold circle rivets at all 4 corners (matches reference)
      const rivetR = 4;
      const rivetPad = 5;
      this.ctx.fillStyle = COLOR_GOLD_BRIGHT;

      // Top-left
      this.ctx.beginPath();
      this.ctx.arc(wallX + rivetPad, wallY + rivetPad, rivetR, 0, Math.PI * 2);
      this.ctx.fill();
      // Top-right
      this.ctx.beginPath();
      this.ctx.arc(wallX + wallW - rivetPad, wallY + rivetPad, rivetR, 0, Math.PI * 2);
      this.ctx.fill();
      // Bottom-left
      this.ctx.beginPath();
      this.ctx.arc(wallX + rivetPad, wallY + wallH - rivetPad, rivetR, 0, Math.PI * 2);
      this.ctx.fill();
      // Bottom-right
      this.ctx.beginPath();
      this.ctx.arc(wallX + wallW - rivetPad, wallY + wallH - rivetPad, rivetR, 0, Math.PI * 2);
      this.ctx.fill();

      // 7. Dark rivet inner dots for depth
      this.ctx.fillStyle = "rgba(20, 35, 25, 0.8)";
      this.ctx.beginPath();
      this.ctx.arc(wallX + rivetPad, wallY + rivetPad, 2, 0, Math.PI * 2);
      this.ctx.fill();
      this.ctx.beginPath();
      this.ctx.arc(wallX + wallW - rivetPad, wallY + rivetPad, 2, 0, Math.PI * 2);
      this.ctx.fill();
      this.ctx.beginPath();
      this.ctx.arc(wallX + rivetPad, wallY + wallH - rivetPad, 2, 0, Math.PI * 2);
      this.ctx.fill();
      this.ctx.beginPath();
      this.ctx.arc(wallX + wallW - rivetPad, wallY + wallH - rivetPad, 2, 0, Math.PI * 2);
      this.ctx.fill();

      this.ctx.restore();
    }

    // Draw Entities
    if (this.player) this.player.draw(this.ctx, ox, oy);
    for (let robot of this.robots) robot.draw(this.ctx, ox, oy);
    for (let er of this.eliteRobots) er.draw(this.ctx, ox, oy);
    if (this.soloman) this.soloman.draw(this.ctx, ox, oy);

    // Lasers
    if (this.laser) this.laser.draw(this.ctx, ox, oy);
    for (let el of this.extraLasers) el.draw(this.ctx, ox, oy);
    for (let el of this.enemyLasers) el.draw(this.ctx, ox, oy);

    // Explosions
    for (let exp of this.explosions) exp.draw(this.ctx);

    // --- HUD PANEL ---
    const hudTop = oy + this.boardHeight + 6;
    const hudH   = WINDOW_HEIGHT - hudTop - 4;

    this.ctx.save();
    // Frame
    this.ctx.fillStyle = "rgb(22, 28, 25)";
    this.ctx.fillRect(this.boardX, hudTop, this.boardWidth, hudH);
    this.ctx.strokeStyle = COLOR_BRONZE;
    this.ctx.lineWidth = 2;
    this.ctx.strokeRect(this.boardX, hudTop, this.boardWidth, hudH);

    this.ctx.fillStyle = COLOR_TEXT_MUTED;
    this.ctx.font = "bold 13px 'Share Tech Mono', monospace";
    this.ctx.fillText("SPY:", this.boardX + 10, hudTop + 18);
    this.ctx.fillText("LEVEL:", this.boardX + 140, hudTop + 18);
    this.ctx.fillText("SCORE:", this.boardX + 280, hudTop + 18);
    this.ctx.fillText("LIVES:", this.boardX + 420, hudTop + 18);
    this.ctx.fillText("TIME:", this.boardX + 560, hudTop + 18);
    this.ctx.fillText("DASH:", this.boardX + 720, hudTop + 18);

    // Values
    this.ctx.fillStyle = COLOR_TEXT_LIGHT;
    this.ctx.font = "bold 15px 'Share Tech Mono', monospace";
    this.ctx.fillText(this.playerName.substring(0, 10), this.boardX + 10, hudTop + 38);

    this.ctx.fillStyle = COLOR_GOLD;
    this.ctx.fillText(`${this.level} / 5`, this.boardX + 140, hudTop + 38);

    this.ctx.fillStyle = COLOR_TEXT_LIGHT;
    this.ctx.fillText(String(this.score), this.boardX + 280, hudTop + 38);

    // Lives icons
    for (let i = 0; i < 3; i++) {
      const lx = this.boardX + 420 + i * 36;
      const ly = hudTop + 22;
      this.ctx.beginPath();
      this.ctx.moveTo(lx + 13, ly);
      this.ctx.lineTo(lx + 26, ly + 7);
      this.ctx.lineTo(lx + 19, ly + 22);
      this.ctx.lineTo(lx + 7, ly + 22);
      this.ctx.lineTo(lx, ly + 7);
      this.ctx.closePath();

      if (i < this.lives) {
        this.ctx.fillStyle = COLOR_GOLD;
        this.ctx.fill();
        // Inner core
        this.ctx.beginPath();
        this.ctx.moveTo(lx + 13, ly + 4);
        this.ctx.lineTo(lx + 22, ly + 9);
        this.ctx.lineTo(lx + 17, ly + 18);
        this.ctx.lineTo(lx + 9, ly + 18);
        this.ctx.lineTo(lx + 4, ly + 9);
        this.ctx.closePath();
        this.ctx.fillStyle = COLOR_CRIMSON;
        this.ctx.fill();
      } else {
        this.ctx.strokeStyle = "rgb(45, 55, 50)";
        this.ctx.lineWidth = 2;
        this.ctx.stroke();
      }
    }

    // Time Bar
    const elapsed = Date.now() - this.secCounter;
    const pct = Math.min(1.0, Math.max(0.0, elapsed / 10000.0));
    
    this.ctx.fillStyle = "rgb(35, 45, 40)";
    this.ctx.fillRect(this.boardX + 560, hudTop + 24, 140, 12);
    this.ctx.strokeStyle = COLOR_GOLD;
    this.ctx.lineWidth = 1;
    this.ctx.strokeRect(this.boardX + 560, hudTop + 24, 140, 12);

    const fw = Math.floor(136 * pct);
    if (fw > 0) {
      this.ctx.fillStyle = COLOR_GOLD_BRIGHT;
      this.ctx.fillRect(this.boardX + 562, hudTop + 26, fw, 8);
    }

    // Dash
    const dc = this.player ? this.player.dashCooldown : 0;
    const dashReady = dc === 0;
    this.ctx.fillStyle = dashReady ? COLOR_PORTAL : COLOR_TEXT_MUTED;
    this.ctx.fillText(dashReady ? "OK" : "...", this.boardX + 720, hudTop + 38);
    this.ctx.restore(); // end HUD save
  }

  loop() {
    if (this.state === "PLAYING") {
      this.updatePhysics();
    } else if (this.state === "LEVEL_UP") {
      this.particles.update();
    } else {
      this.particles.update();
    }
    
    this.draw();
    requestAnimationFrame(() => this.loop());
  }

  run() {
    this.loop();
  }
}

// Initializing the game safely
function initGame() {
  try {
    const canvas = document.getElementById("game-canvas");
    if (!canvas) {
      throw new Error("Canvas element not found!");
    }
    const game = new Game();
    window.game = game;
    game.run();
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
    errDiv.innerText = 'Game Init Error:\n' + err.message + '\n\nStack:\n' + err.stack;
    document.body.appendChild(errDiv);
  }
}

if (document.readyState === "loading") {
  window.addEventListener("DOMContentLoaded", initGame);
} else {
  initGame();
}

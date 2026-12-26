import Phaser from 'phaser';
import { TEX } from '../assets/textureKeys.js';

// Generates ALL placeholder textures procedurally with Phaser Graphics.
// Phase 2 replaces these by loading painted PNGs under the same texture keys.
export default class BootScene extends Phaser.Scene {
  constructor() {
    super('BootScene');
  }

  create() {
    this.makePlayer();
    this.makeGuard();
    this.makeShooter();
    this.makeBullets();
    this.makeSwitches();
    this.makeDoor();
    this.makePortals();
    this.makePickups();
    this.makeCrystals();
    this.makeNature();
    this.makeParticle();
    this.scene.start('MenuScene');
  }

  g(key, w, h, draw) {
    const gfx = this.make.graphics({ x: 0, y: 0, add: false });
    draw(gfx);
    gfx.generateTexture(key, w, h);
    gfx.destroy();
  }

  makePlayer() {
    // Facing right (angle 0). Teal ranger with hood + visible gun arm.
    this.g(TEX.PLAYER, 44, 44, (gfx) => {
      gfx.fillStyle(0x1d6f54); gfx.fillCircle(22, 22, 14);            // body
      gfx.lineStyle(2, 0x0d3f2e, 1); gfx.strokeCircle(22, 22, 14);
      gfx.fillStyle(0x2ea37a); gfx.fillCircle(22, 22, 9);             // inner
      gfx.fillStyle(0x123b2c); gfx.fillCircle(17, 22, 6.5);           // hood/head shadow side
      gfx.fillStyle(0x9fffe0); gfx.fillCircle(19, 19.5, 1.6);         // eye glint
      gfx.fillStyle(0x22303a); gfx.fillRect(26, 19, 15, 6);           // gun barrel
      gfx.fillStyle(0x6ef2ff); gfx.fillRect(37, 20.5, 4, 3);          // barrel tip glow
    });
  }

  makeGuard() {
    // Heavy ruin-guard: dark iron-red with horned helmet, facing right.
    this.g(TEX.GUARD, 48, 48, (gfx) => {
      gfx.fillStyle(0x000000, 0.3); gfx.fillEllipse(24, 28, 40, 20);
      gfx.fillStyle(0x5a2a24); gfx.fillCircle(24, 24, 16);
      gfx.lineStyle(2, 0x2b130f, 1); gfx.strokeCircle(24, 24, 16);
      gfx.fillStyle(0x7d4038); gfx.fillCircle(24, 24, 11);
      gfx.fillStyle(0x9aa4ad); // helmet horns
      gfx.fillTriangle(14, 12, 8, 2, 19, 9);
      gfx.fillTriangle(34, 12, 40, 2, 29, 9);
      gfx.fillStyle(0x1a0b09); gfx.fillRect(27, 18, 12, 5);           // visor slit
      gfx.fillStyle(0xffb03a); gfx.fillRect(29, 19.5, 8, 2);          // burning visor glow
    });
  }

  makeShooter() {
    // Violet crystal acolyte: hooded robe, glowing cyan eyes.
    this.g(TEX.SHOOTER, 44, 44, (gfx) => {
      gfx.fillStyle(0x000000, 0.3); gfx.fillEllipse(22, 26, 34, 18);
      gfx.fillStyle(0x3d2a55); gfx.fillCircle(22, 22, 13);
      gfx.lineStyle(2, 0x1d1030, 1); gfx.strokeCircle(22, 22, 13);
      gfx.fillStyle(0x59407d); gfx.fillCircle(22, 22, 8.5);
      gfx.fillStyle(0x120a1e); gfx.fillCircle(18, 21, 6);             // hood darkness
      gfx.fillStyle(0x6ef2ff); gfx.fillRect(14.5, 19.5, 3, 2); gfx.fillRect(19.5, 19.5, 3, 2); // eyes
      gfx.fillStyle(0x8a5cff); gfx.fillTriangle(22, 30, 17, 38, 27, 38); // robe tail gem
    });
  }

  makeBullets() {
    this.g(TEX.BULLET_PLAYER, 12, 12, (gfx) => {
      gfx.fillStyle(0x6ef2ff, 0.35); gfx.fillCircle(6, 6, 6);
      gfx.fillStyle(0xd8fbff, 1); gfx.fillCircle(6, 6, 2.6);
    });
    this.g(TEX.BULLET_ENEMY, 12, 12, (gfx) => {
      gfx.fillStyle(0xff5cd8, 0.35); gfx.fillCircle(6, 6, 6);
      gfx.fillStyle(0xffd0f4, 1); gfx.fillCircle(6, 6, 2.6);
    });
  }

  makeSwitches() {
    const base = (gfx, runeColor, glow) => {
      gfx.fillStyle(0x000000, 0.35); gfx.fillEllipse(20, 26, 36, 14);
      gfx.fillStyle(0x3f3f48); gfx.fillRoundedRect(2, 6, 36, 24, 4); // stone plate
      gfx.lineStyle(2, 0x232329, 1); gfx.strokeRoundedRect(2, 6, 36, 24, 4);
      gfx.fillStyle(0x2b2b33); gfx.fillRoundedRect(6, 10, 28, 16, 3); // inset
      if (glow) { gfx.fillStyle(runeColor, 0.3); gfx.fillCircle(20, 18, 11); }
      gfx.lineStyle(2, runeColor, 1); gfx.strokeCircle(20, 18, 6);
      gfx.fillStyle(runeColor, 1); gfx.fillCircle(20, 18, 2.2);
    };
    this.g(TEX.SWITCH_OFF, 40, 36, (gfx) => base(gfx, 0x53616b, false));
    this.g(TEX.SWITCH_ON, 40, 36, (gfx) => base(gfx, 0x54f0ff, true));
  }

  makeDoor() {
    // Tall stone slab with glowing rune seam — sealed door.
    this.g(TEX.DOOR, 64, 380, (gfx) => {
      gfx.fillStyle(0x2e2c33); gfx.fillRect(0, 0, 64, 380);
      gfx.fillStyle(0x45434e); gfx.fillRect(4, 4, 56, 372);
      gfx.fillStyle(0x35333d);
      for (let y = 8; y < 372; y += 52) gfx.fillRect(8, y, 48, 4); // block seams
      gfx.fillStyle(0x57555f);
      for (let y = 30; y < 372; y += 104) gfx.fillRect(8, y, 48, 3);
      // central rune seam
      gfx.lineStyle(3, 0x8a5cff, 0.9);
      gfx.beginPath(); gfx.moveTo(32, 30); gfx.lineTo(32, 350); gfx.strokePath();
      gfx.fillStyle(0x8a5cff, 1);
      [80, 160, 240].forEach((y) => gfx.fillCircle(32, y, 5));
    });
  }

  makePortals() {
    const draw = (gfx, ring, core, glow) => {
      gfx.fillStyle(0x000000, 0); 
      gfx.fillStyle(glow, 0.18); gfx.fillEllipse(60, 70, 116, 140);
      gfx.fillStyle(glow, 0.22); gfx.fillEllipse(60, 70, 88, 112);
      gfx.lineStyle(6, ring, 1); gfx.strokeEllipse(60, 70, 72, 96);
      gfx.lineStyle(3, core, 1); gfx.strokeEllipse(60, 70, 46, 70);
      gfx.fillStyle(core, 0.9); gfx.fillEllipse(60, 70, 26, 46);
      gfx.fillStyle(0xffffff, 0.85); gfx.fillEllipse(60, 70, 10, 22);
    };
    this.g(TEX.PORTAL_OFF, 120, 140, (gfx) => draw(gfx, 0x3c3c46, 0x23232b, 0x101018));
    this.g(TEX.PORTAL_ON, 120, 140, (gfx) => draw(gfx, 0x8a5cff, 0x6ef2ff, 0x3a2a6e));
  }

  makePickups() {
    this.g(TEX.PICKUP_AMMO, 30, 22, (gfx) => {
      gfx.fillStyle(0x000000, 0.3); gfx.fillEllipse(15, 18, 26, 7);
      gfx.fillStyle(0x2e4a26); gfx.fillRoundedRect(1, 3, 28, 14, 3);
      gfx.lineStyle(1.5, 0x16270f, 1); gfx.strokeRoundedRect(1, 3, 28, 14, 3);
      gfx.fillStyle(0xd8fbff);
      [8, 15, 22].forEach((x) => gfx.fillRect(x - 1.5, 6, 3, 8));
    });
    this.g(TEX.PICKUP_HEALTH, 28, 28, (gfx) => {
      gfx.fillStyle(0x000000, 0.3); gfx.fillEllipse(14, 24, 24, 7);
      gfx.fillStyle(0xe8ecef); gfx.fillRoundedRect(1, 1, 26, 26, 5);
      gfx.lineStyle(1.5, 0x9aa4ad, 1); gfx.strokeRoundedRect(1, 1, 26, 26, 5);
      gfx.fillStyle(0xe23b3b); gfx.fillRect(11, 5, 6, 18); gfx.fillRect(5, 11, 18, 6);
    });
  }

  makeCrystals() {
    // Large crystal cluster (collider obstacle)
    this.g(TEX.CRYSTAL, 56, 84, (gfx) => {
      gfx.fillStyle(0x000000, 0.3); gfx.fillEllipse(28, 76, 52, 12);
      const shard = (cx, base, w, h, color, hi) => {
        gfx.fillStyle(color);
        gfx.fillTriangle(cx - w / 2, base, cx + w / 2, base, cx, base - h);
        gfx.fillStyle(hi, 0.8);
        gfx.fillTriangle(cx - w / 6, base, cx + w / 6, base, cx, base - h);
      };
      shard(16, 74, 18, 42, 0x2ba8c9, 0x6ef2ff);
      shard(38, 74, 20, 58, 0x3ec9ee, 0xa4f8ff);
      shard(27, 74, 14, 30, 0x1f7f9e, 0x54d8f0);
    });
    // Small ground crystal (decor)
    this.g(TEX.GROUND_CRYSTAL, 26, 22, (gfx) => {
      gfx.fillStyle(0x2ba8c9, 0.9);
      gfx.fillTriangle(4, 20, 12, 20, 8, 4);
      gfx.fillStyle(0x6ef2ff, 0.9);
      gfx.fillTriangle(13, 20, 23, 20, 18, 8);
    });
  }

  makeNature() {
    // Tree: trunk + layered canopy (top-down-ish, tall — Y-sorted by base)
    this.g(TEX.TREE, 76, 96, (gfx) => {
      gfx.fillStyle(0x000000, 0.3); gfx.fillEllipse(38, 88, 64, 13);
      gfx.fillStyle(0x3d2b1a); gfx.fillRect(32, 60, 12, 28); // trunk
      gfx.fillStyle(0x14401f); gfx.fillCircle(38, 34, 26);
      gfx.fillStyle(0x1d5527); gfx.fillCircle(22, 44, 16);
      gfx.fillStyle(0x1d5527); gfx.fillCircle(54, 44, 16);
      gfx.fillStyle(0x2d6e36); gfx.fillCircle(38, 26, 15);
      gfx.fillStyle(0x3f8a49); gfx.fillCircle(31, 24, 6);   // sunlit leaves
    });
    // Rock
    this.g(TEX.ROCK, 64, 46, (gfx) => {
      gfx.fillStyle(0x000000, 0.3); gfx.fillEllipse(32, 40, 56, 10);
      gfx.fillStyle(0x55534e);
      gfx.fillPoints([
        { x: 4, y: 40 }, { x: 10, y: 16 }, { x: 28, y: 6 }, { x: 48, y: 10 }, { x: 60, y: 30 }, { x: 54, y: 40 },
      ], true);
      gfx.fillStyle(0x6e6c66);
      gfx.fillPoints([
        { x: 12, y: 34 }, { x: 16, y: 17 }, { x: 30, y: 9 }, { x: 40, y: 12 }, { x: 30, y: 26 },
      ], true);
    });
    // Ruined pillar
    this.g(TEX.PILLAR, 46, 112, (gfx) => {
      gfx.fillStyle(0x000000, 0.3); gfx.fillEllipse(23, 104, 42, 10);
      gfx.fillStyle(0x494741); gfx.fillRect(6, 18, 34, 86);
      gfx.fillStyle(0x5d5b54); gfx.fillRect(6, 18, 8, 86);
      gfx.fillStyle(0x2f2d28); gfx.fillRect(6, 96, 34, 8);   // base
      gfx.fillStyle(0x5d5b54); gfx.fillRect(2, 10, 42, 10);  // capital
      gfx.fillStyle(0x35332e); gfx.fillRect(2, 4, 42, 6);    // broken top
      gfx.lineStyle(1.5, 0x242218, 1);
      gfx.beginPath(); gfx.moveTo(20, 30); gfx.lineTo(26, 52); gfx.lineTo(18, 74); gfx.strokePath(); // crack
    });
    // Flower (decor)
    this.g(TEX.FLOWER, 12, 12, (gfx) => {
      gfx.fillStyle(0x2d6e36); gfx.fillCircle(6, 9, 3.4);
      gfx.fillStyle(0xffd94a); gfx.fillCircle(6, 4, 2);
      gfx.fillStyle(0xff8ad4); [0, 72, 144, 216, 288].forEach((deg) => {
        const a = (deg * Math.PI) / 180;
        gfx.fillCircle(6 + Math.cos(a) * 3.4, 4 + Math.sin(a) * 3.4, 1.6);
      });
    });
  }

  makeParticle() {
    this.g(TEX.PARTICLE, 8, 8, (gfx) => {
      gfx.fillStyle(0xffffff, 1); gfx.fillCircle(4, 4, 4);
    });
  }
}

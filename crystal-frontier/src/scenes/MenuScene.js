import Phaser from 'phaser';
import { audio } from '../systems/AudioSynth.js';
import { SaveSystem } from '../systems/SaveSystem.js';
import { VERSION_STAMP } from '../version.js';

export default class MenuScene extends Phaser.Scene {
  constructor() {
    super('MenuScene');
  }

  create() {
    const { width, height } = this.scale;
    audio.ensure();
    audio.setMuted(SaveSystem.loadSettings().muted);

    this.cameras.main.setBackgroundColor('#0b1410');
    this.buildBackdrop(width, height);

    // Title
    this.add.text(width / 2, 120, 'CRYSTAL FRONTIER', {
      fontFamily: 'Georgia, serif', fontSize: '56px', fontStyle: 'bold',
      color: '#a4f8ff', stroke: '#123b4a', strokeThickness: 8,
    }).setOrigin(0.5);
    this.add.text(width / 2, 168, 'The Old Ruins await', {
      fontFamily: 'Georgia, serif', fontSize: '17px', color: '#c9b8ff', fontStyle: 'italic',
    }).setOrigin(0.5);

    const save = SaveSystem.load();
    const hasSave = !!save?.levels?.level1;

    const buttons = [];
    // NEW GAME keeps existing records — it just starts a fresh run
    buttons.push(this.makeButton(width / 2, 268, 'NEW GAME', () => {
      this.scene.start('GameScene', { levelId: 'level1' });
    }));
    if (hasSave) {
      buttons.push(this.makeButton(width / 2, 330, 'CONTINUE — LEVEL 1', () => {
        this.scene.start('GameScene', { levelId: 'level1' });
      }));
    }

    // Reset progress — two-step click so it can't be wiped by accident
    this.resetArmed = false;
    const reset = this.add.text(width / 2, height - 126, 'reset progress', {
      fontFamily: 'monospace', fontSize: '12px', color: '#5d7a68',
    }).setOrigin(0.5).setInteractive({ useHandCursor: true });
    reset.on('pointerdown', () => {
      if (!this.resetArmed) {
        this.resetArmed = true;
        reset.setText('click again to erase ALL progress').setColor('#ff8a8a');
        this.time.delayedCall(3000, () => {
          this.resetArmed = false;
          reset.setText('reset progress').setColor('#5d7a68');
        });
      } else {
        SaveSystem.clear();
        audio.uiSelect();
        this.scene.restart();
      }
    });

    // Controls footer
    this.add.text(width / 2, height - 96,
      'WASD — move    Arrows — aim    SPACE — shoot    1 / 2 — weapons\nShift — dash    Esc — pause    M — mute',
      { fontFamily: 'monospace', fontSize: '13px', color: '#8fb8a0', align: 'center', lineSpacing: 6 })
      .setOrigin(0.5);

    if (SaveSystem.isLevelComplete('level1')) {
      const best = SaveSystem.bestTime('level1');
      this.add.text(width / 2, height - 34,
        `✓ LEVEL 1 COMPLETE   •   Best time: ${this.formatTime(best)}`,
        { fontFamily: 'monospace', fontSize: '13px', color: '#54f0ff' }).setOrigin(0.5);
    } else {
      this.add.text(width / 2, height - 34, 'Phase 0 — prototype build',
        { fontFamily: 'monospace', fontSize: '12px', color: '#4a5a50' }).setOrigin(0.5);
    }

    // Build identity — bottom-right corner
    this.add.text(width - 10, height - 12, VERSION_STAMP, {
      fontFamily: 'monospace', fontSize: '11px', color: '#3f5a4c',
    }).setOrigin(1, 1).setScrollFactor(0);

    this.input.keyboard.on('keydown-M', () => {
      const muted = audio.toggleMute();
      SaveSystem.saveSettings({ muted });
      this.showToast(muted ? 'Sound OFF' : 'Sound ON');
    });
  }

  buildBackdrop(width, height) {
    // Painted-gradient backdrop: bright forest glow (left) → dark ruins (right)
    const gfx = this.add.graphics();
    gfx.fillGradientStyle(0x1d4020, 0x0d1018, 0x1d4020, 0x0d1018, 1);
    gfx.fillRect(0, 0, width, height);
    gfx.fillStyle(0x2ea37a, 0.12); gfx.fillRect(0, 0, width * 0.4, height);
    gfx.fillStyle(0x8a5cff, 0.10); gfx.fillRect(width * 0.62, 0, width * 0.38, height);

    // Ground line / ruins silhouette
    gfx.fillStyle(0x090d12, 1);
    gfx.fillRect(0, height - 150, width, 150);

    // Decorative crystals (reuse generated textures)
    const c1 = this.add.image(90, height - 130, 'ground_crystal').setScale(2.2).setAlpha(0.9);
    const c2 = this.add.image(width - 80, height - 128, 'ground_crystal').setScale(2.6).setAlpha(0.9);
    const c3 = this.add.image(width - 210, height - 118, 'ground_crystal').setScale(1.6).setAlpha(0.8);
    [c1, c2, c3].forEach((c, i) => {
      this.tweens.add({ targets: c, alpha: 0.45, duration: 1400 + i * 350, yoyo: true, repeat: -1, ease: 'Sine.easeInOut' });
    });
    this.add.image(150, height - 125, 'crystal').setScale(1.1);
    this.add.image(width - 140, height - 120, 'crystal').setScale(1.35);
    this.add.image(width / 2 + 260, height - 132, 'crystal').setScale(0.8).setAlpha(0.9);
  }

  makeButton(x, y, label, onClick) {
    const bg = this.add.rectangle(x, y, 330, 46, 0x14352a, 0.9)
      .setStrokeStyle(2, 0x3fd9a4, 0.8).setInteractive({ useHandCursor: true });
    const txt = this.add.text(x, y, label, {
      fontFamily: 'monospace', fontSize: '20px', fontStyle: 'bold', color: '#a4f8ff',
    }).setOrigin(0.5);
    bg.on('pointerover', () => { bg.setFillStyle(0x1d5040, 1); txt.setColor('#d8fbff'); audio.uiSelect(); });
    bg.on('pointerout', () => { bg.setFillStyle(0x14352a, 0.9); txt.setColor('#a4f8ff'); });
    bg.on('pointerdown', () => { audio.ensure(); audio.uiSelect(); onClick(); });
    return bg;
  }

  showToast(message) {
    const { width, height } = this.scale;
    const t = this.add.text(width / 2, height - 150, message, {
      fontFamily: 'monospace', fontSize: '14px', color: '#ffe9a4',
    }).setOrigin(0.5).setAlpha(0);
    this.tweens.add({ targets: t, alpha: 1, duration: 120, yoyo: true, hold: 900, onComplete: () => t.destroy() });
  }

  formatTime(ms) {
    if (!ms) return '--:--';
    const total = Math.floor(ms / 1000);
    const m = Math.floor(total / 60).toString().padStart(2, '0');
    const s = (total % 60).toString().padStart(2, '0');
    return `${m}:${s}`;
  }
}

import Phaser from 'phaser';
import { TEX } from '../assets/textureKeys.js';

// Simple bobbing pickup: ammo (+14 rifle) or health (+30 HP).
export default class Pickup extends Phaser.Physics.Arcade.Sprite {
  constructor(scene, x, y, kind) {
    super(scene, x, y, kind === 'ammo' ? TEX.PICKUP_AMMO : TEX.PICKUP_HEALTH);
    scene.add.existing(this);
    scene.physics.add.existing(this);
    this.kind = kind;
    this.body.setAllowGravity(false);
    this.setImmovable(true);
    this.setDepth(20);
    this.baseY = y;
    this.bobPhase = Math.random() * Math.PI * 2;
  }

  update(time) {
    if (!this.active) return;
    this.y = this.baseY + Math.sin(time / 350 + this.bobPhase) * 4;
  }
}

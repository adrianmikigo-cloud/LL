import Phaser from 'phaser';
import { ENEMIES } from '../config/enemies.js';
import { audio } from '../systems/AudioSynth.js';

export default class Enemy extends Phaser.Physics.Arcade.Sprite {
  constructor(scene, x, y, typeId) {
    const config = ENEMIES[typeId];
    super(scene, x, y, config.texture);
    scene.add.existing(this);
    scene.physics.add.existing(this);

    this.config = config;
    this.typeId = typeId;
    this.maxHp = config.maxHp;
    this.hp = config.maxHp;
    this.setCollideWorldBounds(true);
    this.setCircle(typeId === 'guard' ? 14 : 12, typeId === 'guard' ? 10 : 10, typeId === 'guard' ? 10 : 10);
    this.setDepth(45);
    this.lastAttackAt = 0;
    this.strafeDir = Math.random() < 0.5 ? 1 : -1;
    this.strafeFlipAt = 0;
    this.flashUntil = 0; // cheap hit feedback window (no setTintFill -> no WebGL batch break)
  }

  update(time, player) {
    if (!this.active) return;
    // Cheap hit flash recovery: scale pop + alpha blink, no shader changes, no timers
    if (this.flashUntil && time > this.flashUntil) {
      this.flashUntil = 0;
      this.setScale(1).setAlpha(1);
    }
    const dist = Phaser.Math.Distance.Between(this.x, this.y, player.x, player.y);
    if (dist > this.config.aggroRange) {
      this.setVelocity(0, 0);
      return;
    }
    const angleToPlayer = Phaser.Math.Angle.Between(this.x, this.y, player.x, player.y);

    if (this.config.ai === 'chase') {
      if (dist > this.config.attackRange * 0.7) {
        this.setVelocity(Math.cos(angleToPlayer) * this.config.speed, Math.sin(angleToPlayer) * this.config.speed);
      } else {
        this.setVelocity(0, 0);
      }
      this.rotation = angleToPlayer;
      if (dist <= this.config.attackRange && time - this.lastAttackAt >= this.config.attackCooldownMs) {
        const los = this.scene.hasLineOfSight ? this.scene.hasLineOfSight(this.x, this.y, player.x, player.y) : true;
        if (los) {
          this.lastAttackAt = time;
          this.scene.events.emit('enemy-melee', this, this.config.damage);
          // small lunge
          this.setVelocity(Math.cos(angleToPlayer) * 320, Math.sin(angleToPlayer) * 320);
        }
      }
    } else if (this.config.ai === 'ranged') {
      const preferred = this.config.preferredRange;
      if (dist > preferred + 60) {
        this.setVelocity(Math.cos(angleToPlayer) * this.config.speed, Math.sin(angleToPlayer) * this.config.speed);
      } else if (dist < preferred - 80) {
        this.setVelocity(-Math.cos(angleToPlayer) * this.config.speed, -Math.sin(angleToPlayer) * this.config.speed);
      } else {
        // strafe perpendicular, flipping direction periodically
        if (time > this.strafeFlipAt) {
          this.strafeDir *= -1;
          this.strafeFlipAt = time + 1400 + Math.random() * 900;
        }
        const perp = angleToPlayer + Math.PI / 2;
        this.setVelocity(Math.cos(perp) * this.config.speed * 0.7 * this.strafeDir,
                         Math.sin(perp) * this.config.speed * 0.7 * this.strafeDir);
      }
      this.rotation = angleToPlayer;
      if (time - this.lastAttackAt >= this.config.attackCooldownMs) {
        const los = this.scene.hasLineOfSight ? this.scene.hasLineOfSight(this.x, this.y, player.x, player.y) : true;
        if (los) {
          this.lastAttackAt = time;
          this.scene.events.emit('enemy-shoot', this, angleToPlayer);
        }
      }
    }
    this.setDepth(this.y);
  }

  takeDamage(amount) {
    this.hp -= amount;
    // Scale-pop + brief alpha dim instead of setTintFill: avoids the tint-fill WebGL
    // pipeline switch (batch break) and the per-hit delayedCall TimerEvent allocation.
    this.flashUntil = this.scene.time.now + 90;
    this.setScale(1.18).setAlpha(0.75);
    audio.hit();
    return this.hp <= 0;
  }
}

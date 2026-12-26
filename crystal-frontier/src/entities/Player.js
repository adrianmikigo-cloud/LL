import Phaser from 'phaser';
import { TEX } from '../assets/textureKeys.js';
import { WEAPONS, WEAPON_ORDER } from '../config/weapons.js';
import { audio } from '../systems/AudioSynth.js';

const MOVE_SPEED = 265;
const DASH_SPEED = 640;
const DASH_MS = 170;
export const DASH_COOLDOWN_MS = 1100;

export default class Player extends Phaser.Physics.Arcade.Sprite {
  constructor(scene, x, y) {
    super(scene, x, y, TEX.PLAYER);
    scene.add.existing(this);
    scene.physics.add.existing(this);

    this.setCircle(12, 10, 10);
    this.setCollideWorldBounds(true);
    this.setDepth(50);

    // Standalone shadow (does not rotate with the sprite)
    this.shadow = scene.add.ellipse(x, y + 8, 36, 17, 0x000000, 0.32).setDepth(y - 1);

    this.maxHp = 100;
    this.hp = this.maxHp;
    this.weaponId = 'pistol';
    this.ammo = { rifle: WEAPONS.rifle.ammo }; // pistol is Infinity by config
    this.lastShotAt = 0;
    this.lastDashAt = -DASH_COOLDOWN_MS;
    this.dashUntil = 0;
    this.invulnerableUntil = 0;

    this.keys = scene.input.keyboard.addKeys({
      up: 'W', down: 'S', left: 'A', right: 'D',
      up2: 'UP', down2: 'DOWN', left2: 'LEFT', right2: 'RIGHT',
      dash: 'SHIFT',
    });
  }

  get weapon() {
    return WEAPONS[this.weaponId];
  }

  currentAmmo() {
    return this.weapon.ammo === Infinity ? Infinity : this.ammo[this.weaponId];
  }

  switchWeapon(id) {
    if (!WEAPONS[id] || this.weaponId === id) return;
    this.weaponId = id;
    audio.uiSelect();
  }

  cycleWeapon() {
    const idx = WEAPON_ORDER.indexOf(this.weaponId);
    this.switchWeapon(WEAPON_ORDER[(idx + 1) % WEAPON_ORDER.length]);
  }

  addAmmo(id, amount) {
    this.ammo[id] = (this.ammo[id] || 0) + amount;
  }

  heal(amount) {
    this.hp = Math.min(this.maxHp, this.hp + amount);
  }

  tryFire(time, aimAngle) {
    if (time - this.lastShotAt < this.weapon.cooldownMs) return null;
    const weaponAmmo = this.currentAmmo();
    if (weaponAmmo !== Infinity && weaponAmmo <= 0) {
      audio.denied();
      return null;
    }
    this.lastShotAt = time;
    if (weaponAmmo !== Infinity) this.ammo[this.weaponId] -= 1;

    const spread = Phaser.Math.DegToRad(this.weapon.spreadDeg);
    const angle = aimAngle + Phaser.Math.FloatBetween(-spread, spread);
    if (this.weapon.sound === 'rifleShot') audio.rifleShot(); else audio.shoot();
    return { angle, damage: this.weapon.damage, speed: this.weapon.bulletSpeed };
  }

  tryDash(time) {
    if (time - this.lastDashAt < DASH_COOLDOWN_MS) return false;
    const move = this.moveVector();
    if (move.lengthSq() === 0) return false;
    this.lastDashAt = time;
    this.dashUntil = time + DASH_MS;
    this.invulnerableUntil = Math.max(this.invulnerableUntil, time + DASH_MS);
    audio.dash();
    return true;
  }

  moveVector() {
    const k = this.keys;
    let x = 0; let y = 0;
    if (k.left.isDown || k.left2.isDown) x -= 1;
    if (k.right.isDown || k.right2.isDown) x += 1;
    if (k.up.isDown || k.up2.isDown) y -= 1;
    if (k.down.isDown || k.down2.isDown) y += 1;
    if (x !== 0 && y !== 0) { x *= Math.SQRT1_2; y *= Math.SQRT1_2; }
    return new Phaser.Math.Vector2(x, y);
  }

  update(time) {
    const move = this.moveVector();
    const dashing = time < this.dashUntil;
    const speed = dashing ? DASH_SPEED : MOVE_SPEED;
    if (dashing) {
      this.setVelocity(move.x * speed, move.y * speed);
      this.setAlpha(0.65);
    } else {
      this.setVelocity(move.x * speed, move.y * speed);
      this.setAlpha(1);
    }
    // Aim at pointer
    const pointer = this.scene.input.activePointer;
    const worldPoint = pointer.positionToCamera(this.scene.cameras.main);
    this.rotation = Phaser.Math.Angle.Between(this.x, this.y, worldPoint.x, worldPoint.y);
    // Keep shadow glued to the player, below terrain decor but under the player sprite
    if (this.shadow) {
      this.shadow.x = this.x;
      this.shadow.y = this.y + 8;
      this.shadow.setDepth(this.y - 1);
    }
    // Invulnerability blink
    if (time < this.invulnerableUntil && !dashing) {
      this.setAlpha(Math.floor(time / 90) % 2 === 0 ? 0.4 : 1);
    }
    this.setDepth(this.y);
  }

  takeDamage(amount, time) {
    if (time < this.invulnerableUntil) return false;
    this.hp = Math.max(0, this.hp - amount);
    this.invulnerableUntil = time + 700;
    audio.playerHurt();
    return true;
  }
}

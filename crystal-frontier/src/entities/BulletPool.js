import Phaser from 'phaser';
import { TEX } from '../assets/textureKeys.js';

// Object-pooled bullet group. Owner: 'player' | 'enemy'.
export default class BulletPool {
  constructor(scene, owner, texture) {
    this.scene = scene;
    this.owner = owner;
    this.group = scene.physics.add.group({
      classType: Phaser.Physics.Arcade.Image,
      maxSize: 80,
      runChildUpdate: false,
    });
    this.texture = texture;
  }

  fire(x, y, angleRad, speed, damage) {
    let bullet = this.group.getFirstDead(false);
    if (!bullet) {
      bullet = this.group.create(x, y, this.texture);
    } else {
      bullet.setTexture(this.texture);
      bullet.enableBody(true, x, y, true, true);
    }
    if (!bullet) return null;
    bullet.setActive(true).setVisible(true);
    bullet.setDepth(15);
    bullet.damage = damage;
    bullet.firedAt = this.scene.time.now;
    this.scene.physics.velocityFromRotation(angleRad, speed, bullet.body.velocity);
    return bullet;
  }

  release(bullet) {
    if (!bullet || !bullet.active) return;
    bullet.setActive(false).setVisible(false);
    bullet.body.stop();
    bullet.disableBody(true, true);
  }

  releaseIfExpired(lifespanMs = 1600) {
    const now = this.scene.time.now;
    this.group.children.iterate((bullet) => {
      if (bullet && bullet.active && now - bullet.firedAt > lifespanMs) this.release(bullet);
    });
  }

  releaseAll() {
    this.group.children.iterate((bullet) => this.release(bullet));
  }
}

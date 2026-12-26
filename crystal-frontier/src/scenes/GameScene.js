import Phaser from 'phaser';
import { TEX } from '../assets/textureKeys.js';
import { LEVEL_1 } from '../levels/level1.js';
import { audio } from '../systems/AudioSynth.js';
import { VERSION_STAMP } from '../version.js';
import { SaveSystem } from '../systems/SaveSystem.js';
import Player, { DASH_COOLDOWN_MS } from '../entities/Player.js';
import { segmentIntersectsRect } from '../systems/geometry.js';
import Enemy from '../entities/Enemy.js';
import Pickup from '../entities/Pickup.js';
import BulletPool from '../entities/BulletPool.js';

const LEVELS = { level1: LEVEL_1 };

export default class GameScene extends Phaser.Scene {
  constructor() {
    super('GameScene');
  }

  init(data) {
    this.levelId = data?.levelId || 'level1';
    this.level = LEVELS[this.levelId];
  }

  create() {
    const L = this.level;
    this.physics.world.resume();
    this.events.off('enemy-shoot');
    this.events.off('enemy-melee');
    this.physics.world.setBounds(0, 0, L.width, L.height);

    audio.ensure();
    audio.setMuted(SaveSystem.loadSettings().muted);

    this.buildBackground();
    this.buildWallsAndObstacles();
    this.buildDecor();
    this.buildHints();

    // Door + portal
    this.doorOpen = false;
    this.switchesOn = 0;
    this.doorGroup = this.physics.add.staticGroup();
    this.door = this.doorGroup.create(L.door.x, L.door.y, TEX.DOOR);
    this.door.setDepth(60);
    this.portal = this.add.image(L.portal.x, L.portal.y, TEX.PORTAL_OFF).setDepth(30);
    this.portalActive = false;

    // Switches
    this.switchSprites = this.physics.add.staticGroup();
    this.switches = L.switches.map((s) => {
      const sprite = this.switchSprites.create(s.x, s.y, TEX.SWITCH_OFF);
      sprite.activated = false;
      sprite.setDepth(12);
      return sprite;
    });

    // Pickups
    this.pickupGroup = this.add.group({ classType: Pickup, runChildUpdate: true });
    L.pickups.forEach((p) => this.spawnPickup(p.kind, p.x, p.y));

    // Enemies
    this.enemies = this.add.group({ classType: Enemy, runChildUpdate: false });
    L.enemies.forEach((e) => {
      const enemy = new Enemy(this, e.x, e.y, e.type);
      enemy.lastAttackAt = this.time.now + 900; // wind-up grace at level start
      this.enemies.add(enemy);
    });

    // Player
    this.player = new Player(this, L.playerStart.x, L.playerStart.y);

    // Bullets
    this.playerBullets = new BulletPool(this, 'player', TEX.BULLET_PLAYER);
    this.enemyBullets = new BulletPool(this, 'enemy', TEX.BULLET_ENEMY);

    // Colliders
    this.physics.add.collider(this.player, this.obstacleBodies);
    this.physics.add.collider(this.enemies, this.obstacleBodies);
    this.physics.add.collider(this.player, this.enemies);
    this.physics.add.collider(this.enemies, this.enemies);
    this.physics.add.collider(this.playerBullets.group, this.obstacleBodies, (b) => this.playerBullets.release(b));
    this.physics.add.collider(this.enemyBullets.group, this.obstacleBodies, (b) => this.enemyBullets.release(b));
    this.physics.add.collider(this.playerBullets.group, this.doorGroup, (b) => this.playerBullets.release(b));
    this.physics.add.collider(this.enemyBullets.group, this.doorGroup, (b) => this.enemyBullets.release(b));
    this.physics.add.collider(this.player, this.doorGroup);
    this.physics.add.collider(this.enemies, this.doorGroup);
    this.physics.add.collider(this.player, this.frameBodies);
    this.physics.add.collider(this.enemies, this.frameBodies);
    this.physics.add.collider(this.playerBullets.group, this.frameBodies, (b) => this.playerBullets.release(b));
    this.physics.add.collider(this.enemyBullets.group, this.frameBodies, (b) => this.enemyBullets.release(b));

    this.physics.add.overlap(this.playerBullets.group, this.enemies, (bullet, enemy) => {
      this.playerBullets.release(bullet);
      this.damageEnemy(enemy, bullet.damage);
    });
    this.physics.add.overlap(this.enemyBullets.group, this.player, (bullet) => {
      this.enemyBullets.release(bullet);
      this.hurtPlayer(bullet.damage);
    });
    this.physics.add.overlap(this.player, this.pickupGroup, (_player, pickup) => this.collectPickup(pickup));
    this.physics.add.overlap(this.player, this.switchSprites, (_player, switchSprite) => this.activateSwitch(switchSprite));

    // Combat events from enemies
    this.events.on('enemy-shoot', (enemy, angle) => {
      this.enemyBullets.fire(enemy.x + Math.cos(angle) * 18, enemy.y + Math.sin(angle) * 18, angle, enemy.config.bulletSpeed, enemy.config.damage);
      audio.enemyShoot();
    });
    this.events.on('enemy-melee', (enemy, damage) => {
      const dist = Phaser.Math.Distance.Between(enemy.x, enemy.y, this.player.x, this.player.y);
      if (dist < enemy.config.attackRange + 14) this.hurtPlayer(damage);
    });

    // Camera
    this.cameras.main.setBounds(0, 0, L.width, L.height);
    this.cameras.main.startFollow(this.player, true, 0.12, 0.12);
    this.cameras.main.fadeIn(500, 6, 10, 8);

    this.buildHud();
    this.setupInput();

    // Only active (unpaused, unfinished) playtime counts toward HUD timer and best time
    this.activeTime = 0;
    this.gameOver = false;
    this.levelComplete = false;
    this.paused = false;

    this.showObjective(this.level.objectiveStart, 4200);
  }

  // ---------- World building ----------

  mulberry32(seed) {
    return function () {
      let t = (seed += 0x6d2b79f5);
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  buildBackground() {
    const L = this.level;
    const key = `bg_${this.levelId}`;
    // Render the ~170-shape backdrop once into a texture (was: re-drawn every frame)
    if (!this.textures.exists(key)) {
      this.renderBackgroundToTexture(L, key);
    }
    this.add.image(0, 0, key).setOrigin(0, 0).setDepth(0);
  }

  renderBackgroundToTexture(L, key) {
    const rand = this.mulberry32(1337);
    const gfx = this.add.graphics();

    // Zone bases
    for (const zone of L.zones) {
      if (zone.type === 'forest') gfx.fillStyle(0x1c3d1e).fillRect(zone.x, 0, zone.width, L.height);
      if (zone.type === 'ruins') gfx.fillStyle(0x322f2a).fillRect(zone.x, 0, zone.width, L.height);
      if (zone.type === 'clearing') gfx.fillStyle(0x11131f).fillRect(zone.x, 0, zone.width, L.height);
    }

    // Forest floor variation
    for (let i = 0; i < 70; i++) {
      const x = rand() * 900; const y = rand() * L.height;
      gfx.fillStyle([0x234a24, 0x182f1a, 0x2a5528][Math.floor(rand() * 3)], 0.75);
      gfx.fillEllipse(x, y, 60 + rand() * 130, 30 + rand() * 70);
    }
    // Winding dirt path through the forest
    gfx.lineStyle(96, 0x373026, 1);
    gfx.beginPath();
    gfx.moveTo(-20, 830);
    const pathPoints = [[250, 800], [480, 840], [700, 800], [905, 815]];
    pathPoints.forEach(([x, y]) => gfx.lineTo(x, y));
    gfx.strokePath();
    gfx.lineStyle(58, 0x463d2f, 1);
    gfx.beginPath(); gfx.moveTo(-20, 830);
    pathPoints.forEach(([x, y]) => gfx.lineTo(x, y));
    gfx.strokePath();

    // Ruins floor: cracked stone grid
    gfx.lineStyle(2, 0x292722, 0.9);
    for (let x = 900; x <= 1600; x += 90) { gfx.beginPath(); gfx.moveTo(x, 0); gfx.lineTo(x, L.height); gfx.strokePath(); }
    for (let y = 45; y <= L.height; y += 90) { gfx.beginPath(); gfx.moveTo(900, y); gfx.lineTo(1600, y); gfx.strokePath(); }
    for (let i = 0; i < 26; i++) { // cracks
      const x = 900 + rand() * 700; const y = rand() * L.height;
      gfx.lineStyle(2, 0x1f1d1a, 0.9);
      gfx.beginPath(); gfx.moveTo(x, y);
      gfx.lineTo(x + (rand() - 0.5) * 130, y + (rand() - 0.5) * 130);
      gfx.strokePath();
    }
    for (let i = 0; i < 24; i++) { // moss patches
      gfx.fillStyle(0x263f22, 0.55);
      gfx.fillEllipse(900 + rand() * 700, rand() * L.height, 40 + rand() * 80, 18 + rand() * 40);
    }

    // Crystal clearing ambience: violet floor haze + faint cyan glints
    for (let i = 0; i < 46; i++) {
      gfx.fillStyle([0x1a1830, 0x16142a, 0x201d38][Math.floor(rand() * 3)], 0.8);
      gfx.fillEllipse(1600 + rand() * 1000, rand() * L.height, 70 + rand() * 140, 36 + rand() * 80);
    }
    for (let i = 0; i < 34; i++) {
      gfx.fillStyle(0x54f0ff, 0.28);
      gfx.fillCircle(1600 + rand() * 960, rand() * L.height, 1.5 + rand() * 2.4);
    }

    // Soft zone seams
    const seam = (x) => {
      for (let i = 0; i < 5; i++) {
        gfx.fillStyle(0x05070a, 0.16 - i * 0.03);
        gfx.fillRect(x - 30 + i * 12, 0, 12, L.height);
        gfx.fillRect(x + 18 - i * 12, 0, 12, L.height);
      }
    };
    seam(900); seam(1600);

    // Portal chamber glow
    gfx.fillStyle(0x2a2250, 0.5); gfx.fillEllipse(2520, 800, 220, 420);

    // Visible rock framing the door passage
    gfx.fillStyle(0x0a0d12);
    L.doorFrameWalls.forEach((w) => gfx.fillRect(w.x - w.width / 2, w.y - w.height / 2, w.width, w.height));
    gfx.fillStyle(0x181c26);
    L.doorFrameWalls.forEach((w) => gfx.fillRect(w.x - w.width / 2 + 6, w.y - w.height / 2 + 6, w.width - 12, w.height - 12));

    // World border (visual)
    const b = L.border;
    gfx.fillStyle(0x05090a, 1);
    gfx.fillRect(0, 0, L.width, b); gfx.fillRect(0, L.height - b, L.width, b);
    gfx.fillRect(0, 0, b, L.height); gfx.fillRect(L.width - b, 0, b, L.height);
    gfx.lineStyle(3, 0x18261c, 1);
    gfx.strokeRect(b, b, L.width - b * 2, L.height - b * 2);

    gfx.generateTexture(key, L.width, L.height);
    gfx.destroy();
  }

  buildWallsAndObstacles() {
    const L = this.level;
    this.obstacleBodies = this.physics.add.staticGroup();
    this.frameBodies = this.physics.add.staticGroup();

    // Internal door-frame walls (physics-only; painted in background)
    L.doorFrameWalls.forEach((w) => {
      const rect = this.add.rectangle(w.x, w.y, w.width, w.height, 0x000000, 0);
      this.physics.add.existing(rect, true);
      this.frameBodies.add(rect);
    });

    // Obstacles → sprites with static bodies
    L.obstacles.forEach((o) => {
      const key = { tree: TEX.TREE, rock: TEX.ROCK, pillar: TEX.PILLAR, crystal: TEX.CRYSTAL }[o.kind];
      const sprite = this.physics.add.staticSprite(o.x, o.y, key);
      sprite.setScale(o.scale ?? 1);
      sprite.setDepth(o.y + 40);
      sprite.refreshBody();
      this.obstacleBodies.add(sprite);
      // Shrink collider to base of tall obstacles so they feel fair
      const body = sprite.body;
      if (o.kind === 'tree' || o.kind === 'pillar' || o.kind === 'crystal') {
        const s = o.scale ?? 1;
        const baseW = (o.kind === 'tree' ? 30 : 26) * s;
        const baseH = 22 * s;
        body.setSize(baseW, baseH);
        body.setOffset((sprite.width - baseW) / 2, sprite.height - baseH - 2 * s);
      }
    });
  }

  buildDecor() {
    const L = this.level;
    L.decor.forEach((d) => {
      const key = d.kind === 'flower' ? TEX.FLOWER : TEX.GROUND_CRYSTAL;
      this.add.image(d.x, d.y, key).setDepth(2).setAlpha(0.95);
    });
  }

  buildHints() {
    const L = this.level;
    L.hints.forEach((h) => {
      this.add.text(h.x, h.y, h.text, {
        fontFamily: 'monospace', fontSize: '13px', color: '#d7ecd9',
        backgroundColor: 'rgba(5,10,8,0.55)', padding: { x: 8, y: 4 },
      }).setOrigin(0.5).setDepth(11);
    });
  }

  /** True when no obstacle / door-frame / sealed door blocks the line between two points. */
  hasLineOfSight(x1, y1, x2, y2) {
    const bodies = [];
    const collect = (group) => group?.getChildren().forEach((o) => { if (o.body) bodies.push(o.body); });
    collect(this.obstacleBodies);
    collect(this.frameBodies);
    if (!this.doorOpen && this.door?.body) bodies.push(this.door.body);
    return !bodies.some((b) => segmentIntersectsRect(x1, y1, x2, y2, b.x, b.y, b.width, b.height));
  }

  spawnPickup(kind, x, y) {
    const pickup = new Pickup(this, x, y, kind);
    this.pickupGroup.add(pickup);
    return pickup;
  }

  // ---------- HUD ----------

  buildHud() {
    const s = (style) => Object.assign({ fontFamily: 'monospace' }, style);
    this.hud = {};
    const D = 1000;

    // HP bar
    this.hud.hpBg = this.add.rectangle(16, 18, 224, 20, 0x05090a, 0.75).setOrigin(0, 0).setScrollFactor(0).setDepth(D);
    this.hud.hpBg.setStrokeStyle(2, 0x2c3a30, 1);
    this.hud.hpFill = this.add.rectangle(19, 21, 218, 14, 0x3fd9a4, 1).setOrigin(0, 0).setScrollFactor(0).setDepth(D + 1);
    this.hud.hpText = this.add.text(20, 2, 'HP', s({ fontSize: '10px', color: '#7ea892' })).setScrollFactor(0).setDepth(D + 1);

    // Weapon + ammo
    this.hud.weapon = this.add.text(16, 46, 'Pistol', s({ fontSize: '19px', fontStyle: 'bold', color: '#a4f8ff' })).setScrollFactor(0).setDepth(D);
    this.hud.ammo = this.add.text(16, 70, 'Ammo: ∞', s({ fontSize: '14px', color: '#d8fbff' })).setScrollFactor(0).setDepth(D);
    this.hud.weaponHint = this.add.text(16, 92, '1 / 2 — switch weapon', s({ fontSize: '10px', color: '#5d7a68' })).setScrollFactor(0).setDepth(D);

    // Dash cooldown bar
    this.hud.dashBg = this.add.rectangle(16, 112, 110, 6, 0x05090a, 0.8).setOrigin(0, 0).setScrollFactor(0).setDepth(D);
    this.hud.dashFill = this.add.rectangle(16, 112, 110, 6, 0x8a5cff, 1).setOrigin(0, 0).setScrollFactor(0).setDepth(D + 1);
    this.hud.dashLabel = this.add.text(132, 108, 'DASH', s({ fontSize: '10px', color: '#a58cff' })).setScrollFactor(0).setDepth(D);

    // Switches (top-right)
    this.hud.switchLabel = this.add.text(944, 14, 'SEALS', s({ fontSize: '11px', color: '#a58cff' })).setOrigin(1, 0).setScrollFactor(0).setDepth(D);
    this.hud.switchIcons = [];
    for (let i = 0; i < 3; i++) {
      this.hud.switchIcons.push(
        this.add.image(944 - 66 + i * 28, 40, TEX.SWITCH_OFF).setScale(0.72).setScrollFactor(0).setDepth(D)
      );
    }

    // Timer
    this.hud.timer = this.add.text(944, 56, '00:00', s({ fontSize: '14px', color: '#8fb8a0' })).setOrigin(1, 0).setScrollFactor(0).setDepth(D);
    this.hud.versionStamp = this.add.text(944, 530, VERSION_STAMP, s({ fontSize: '10px', color: '#3f5a4c' })).setOrigin(1, 1).setScrollFactor(0).setDepth(D);
    this.hud.fps = this.add.text(14, 530, 'FPS --', s({ fontSize: '10px', color: '#3f5a4c' })).setOrigin(0, 1).setScrollFactor(0).setDepth(D);
    this._fpsAccum = 0;

    // Objective banner (top-center, fades)
    this.hud.objective = this.add.text(480, 26, '', s({
      fontSize: '16px', color: '#ffe9a4', backgroundColor: 'rgba(5,10,8,0.6)', padding: { x: 14, y: 6 },
    })).setOrigin(0.5, 0).setScrollFactor(0).setDepth(D).setAlpha(0);

    // Sound hint (bottom-right)
    this.hud.sound = this.add.text(944, 524, '', s({ fontSize: '11px', color: '#5d7a68' })).setOrigin(1, 1).setScrollFactor(0).setDepth(D);
    this.refreshSoundHud();

    // Damage vignette flash
    this.hurtFlash = this.add.rectangle(480, 270, 960, 540, 0xd42b2b, 0.32).setScrollFactor(0).setDepth(999).setVisible(false);
  }

  refreshSoundHud() {
    this.hud.sound.setText(audio.muted ? 'M — sound OFF' : 'M — sound ON');
  }

  showObjective(text, holdMs = 3000) {
    this.hud.objective.setText(text);
    this.tweens.killTweensOf(this.hud.objective);
    this.hud.objective.setAlpha(0);
    this.tweens.add({
      targets: this.hud.objective, alpha: 1, duration: 250,
      hold: holdMs, yoyo: true, ease: 'Sine.easeInOut',
    });
  }

  updateHud() {
    const h = this.hud;
    const hpRatio = this.player.hp / this.player.maxHp;
    h.hpFill.scaleX = hpRatio;
    const hpColor = hpRatio > 0.5 ? 0x3fd9a4 : hpRatio > 0.25 ? 0xe8b53a : 0xe23b3b;
    if (h._hpColor !== hpColor) { h.hpFill.setFillStyle(hpColor); h._hpColor = hpColor; }

    if (h._weapon !== this.player.weapon.name) {
      h.weapon.setText(this.player.weapon.name);
      h._weapon = this.player.weapon.name;
    }
    const ammo = this.player.currentAmmo();
    const ammoText = ammo === Infinity ? 'Ammo: ∞' : `Ammo: ${ammo}`;
    if (h._ammoText !== ammoText) { h.ammo.setText(ammoText); h._ammoText = ammoText; }
    const ammoColor = ammo !== Infinity && ammo <= 5 ? '#ff8a8a' : '#d8fbff';
    if (h._ammoColor !== ammoColor) { h.ammo.setColor(ammoColor); h._ammoColor = ammoColor; }

    // Dash cooldown
    const elapsed = this.time.now - this.player.lastDashAt;
    const ratio = Phaser.Math.Clamp(elapsed / DASH_COOLDOWN_MS, 0, 1);
    h.dashFill.scaleX = ratio;
    const dashColor = ratio >= 1 ? 0x8a5cff : 0x4a3a70;
    if (h._dashColor !== dashColor) { h.dashFill.setFillStyle(dashColor); h._dashColor = dashColor; }

    // Timer counts only active playtime (frozen while paused / dead / complete)
    const t = Math.max(0, Math.floor(this.activeTime / 1000));
    const m = Math.floor(t / 60).toString().padStart(2, '0');
    const sec = (t % 60).toString().padStart(2, '0');
    const timerText = `${m}:${sec}`;
    if (h._timerText !== timerText) { h.timer.setText(timerText); h._timerText = timerText; }
  }

  // ---------- Input ----------

  setupInput() {
    this.input.keyboard.on('keydown-ESC', () => {
      if (this.gameOver || this.levelComplete) return;
      this.togglePause();
    });
    this.input.keyboard.on('keydown-M', () => {
      const muted = audio.toggleMute();
      SaveSystem.saveSettings({ muted });
      this.refreshSoundHud();
    });
    this.input.keyboard.on('keydown-ONE', () => this.player.switchWeapon('pistol'));
    this.input.keyboard.on('keydown-TWO', () => this.player.switchWeapon('rifle'));
    this.input.keyboard.on('keydown-R', () => { if (this.gameOver) this.restartLevel(); });
  }

  togglePause() {
    this.paused = !this.paused;
    if (this.paused) {
      this.physics.world.pause();
      this.buildPauseOverlay();
    } else {
      this.physics.world.resume();
      if (this.pauseOverlay) { this.pauseOverlay.destroy(); this.pauseOverlay = null; }
    }
  }

  buildPauseOverlay() {
    const c = this.add.container(0, 0).setScrollFactor(0).setDepth(1001);
    const dim = this.add.rectangle(480, 270, 960, 540, 0x000000, 0.62);
    const panel = this.add.rectangle(480, 270, 380, 330, 0x0d1a14, 0.96).setStrokeStyle(2, 0x3fd9a4, 0.7);
    const title = this.add.text(480, 158, 'PAUSED', {
      fontFamily: 'monospace', fontSize: '30px', fontStyle: 'bold', color: '#a4f8ff',
    }).setOrigin(0.5);
    c.add([dim, panel, title]);

    const makeBtn = (y, label, onClick) => {
      const bg = this.add.rectangle(480, y, 260, 40, 0x14352a, 1).setStrokeStyle(1.5, 0x3fd9a4, 0.8).setInteractive({ useHandCursor: true });
      const txt = this.add.text(480, y, label, { fontFamily: 'monospace', fontSize: '16px', color: '#a4f8ff' }).setOrigin(0.5);
      bg.on('pointerover', () => bg.setFillStyle(0x1d5040));
      bg.on('pointerout', () => bg.setFillStyle(0x14352a));
      bg.on('pointerdown', () => { audio.uiSelect(); onClick(); });
      c.add([bg, txt]);
    };
    makeBtn(228, 'RESUME', () => this.togglePause());
    makeBtn(284, 'RESTART LEVEL', () => { this.physics.world.resume(); this.restartLevel(); });
    makeBtn(340, 'QUIT TO MENU', () => { this.physics.world.resume(); this.scene.start('MenuScene'); });
    makeBtn(396, audio.muted ? 'SOUND: OFF' : 'SOUND: ON', () => {
      const muted = audio.toggleMute();
      SaveSystem.saveSettings({ muted });
      this.refreshSoundHud();
      this.pauseOverlay.destroy();
      this.pauseOverlay = null;
      this.buildPauseOverlay();
    });
    this.pauseOverlay = c;
  }

  restartLevel() {
    this.scene.restart({ levelId: this.levelId });
  }

  // ---------- Combat ----------

  hurtPlayer(amount) {
    const now = this.time.now;
    if (this.player.takeDamage(amount, now)) {
      this.cameras.main.shake(120, 0.008);
      this.hurtFlash.setVisible(true).setAlpha(0.32);
      this.tweens.add({ targets: this.hurtFlash, alpha: 0, duration: 420, onComplete: () => this.hurtFlash.setVisible(false) });
      if (this.player.hp <= 0) this.onPlayerDeath();
    }
  }

  damageEnemy(enemy, damage) {
    const killed = enemy.takeDamage(damage);
    if (killed) {
      this.spawnBurst(enemy.x, enemy.y, enemy.typeId === 'guard' ? 0xff6a4a : 0xc08aff);
      audio.enemyDie();
      // Drop chance: ammo 30% / health 15%
      const roll = Math.random();
      if (roll < 0.3) this.spawnPickup('ammo', enemy.x, enemy.y);
      else if (roll < 0.45) this.spawnPickup('health', enemy.x, enemy.y);
      enemy.destroy();
    }
  }

  spawnBurst(x, y, color) {
    if (!this._burstPool) {
      // Preallocated particle sprites, reused — kills no longer allocate/destroy 12 images each
      this._burstPool = [];
      for (let i = 0; i < 96; i++) {
        const img = this.add.image(-1000, -1000, TEX.PARTICLE).setDepth(80).setVisible(false).setActive(false);
        this._burstPool.push(img);
      }
    }
    let spawned = 0;
    for (let i = 0; i < 12; i++) {
      const p = this._burstPool.find((img) => !img.active);
      if (!p) break; // all particles busy — skip the rest rather than stutter
      spawned += 1;
      p.setActive(true).setVisible(true).setPosition(x, y).setTint(color)
       .setAlpha(1).setScale(Phaser.Math.FloatBetween(0.6, 1.4));
      const angle = Math.random() * Math.PI * 2;
      const dist = Phaser.Math.Between(24, 64);
      this.tweens.add({
        targets: p,
        x: x + Math.cos(angle) * dist,
        y: y + Math.sin(angle) * dist,
        alpha: 0, scale: 0.2,
        duration: Phaser.Math.Between(350, 650),
        ease: 'Cubic.easeOut',
        onComplete: () => p.setActive(false).setVisible(false).setAlpha(1).setPosition(-1000, -1000),
      });
    }
  }

  collectPickup(pickup) {
    if (!pickup.active) return;
    if (pickup.kind === 'ammo') {
      this.player.addAmmo('rifle', 14);
      this.showObjective('+14 Energy Rifle ammo', 1200);
    } else {
      this.player.heal(30);
      this.showObjective('+30 HP', 1200);
    }
    audio.pickup();
    pickup.destroy();
  }

  activateSwitch(switchSprite) {
    if (switchSprite.activated) return;
    switchSprite.activated = true;
    switchSprite.setTexture(TEX.SWITCH_ON);
    this.switchesOn += 1;
    audio.switchOn();
    this.hud.switchIcons[this.switchesOn - 1].setTexture(TEX.SWITCH_ON);
    this.spawnBurst(switchSprite.x, switchSprite.y, 0x54f0ff);

    if (this.switchesOn >= 3) {
      this.openStoneDoor();
    } else {
      this.showObjective(`Ancient seal activated (${this.switchesOn}/3)`, 1600);
    }
  }

  openStoneDoor() {
    this.doorOpen = true;
    audio.doorOpen();
    this.cameras.main.shake(600, 0.006);
    this.showObjective('The stone door grinds open…', 2600);
    // Stop colliding with the door immediately, then fade + destroy the sprite
    this.doorGroup.remove(this.door);
    this.tweens.add({
      targets: this.door, alpha: 0, duration: 700, ease: 'Sine.easeIn',
      onComplete: () => this.door.destroy(),
    });

    this.portalActive = true;
    this.portal.setTexture(TEX.PORTAL_ON);
    this.tweens.add({ targets: this.portal, scale: 1.12, duration: 900, yoyo: true, repeat: -1, ease: 'Sine.easeInOut' });
    // Let the "door grinds open" message land first, then prompt for the portal
    this.time.delayedCall(2600, () => {
      if (this.doorOpen && !this.gameOver && !this.levelComplete) this.showObjective('Enter the portal', 2400);
    });
  }

  // ---------- End states ----------

  onPlayerDeath() {
    if (this.gameOver) return;
    this.gameOver = true;
    this.physics.world.pause();
    this.spawnBurst(this.player.x, this.player.y, 0x3fd9a4);
    this.player.setVisible(false);
    this.player.shadow?.setVisible(false);

    const c = this.add.container(0, 0).setScrollFactor(0).setDepth(1001);
    c.add(this.add.rectangle(480, 270, 960, 540, 0x140608, 0.72));
    c.add(this.add.text(480, 200, 'YOU DIED', {
      fontFamily: 'Georgia, serif', fontSize: '52px', fontStyle: 'bold', color: '#ff6a5a', stroke: '#3a0d08', strokeThickness: 6,
    }).setOrigin(0.5));
    c.add(this.add.text(480, 262, 'The ruins claim another explorer.', {
      fontFamily: 'monospace', fontSize: '14px', color: '#c98f86',
    }).setOrigin(0.5));
    const retry = this.add.text(480, 336, '[ PRESS R TO RETRY ]', {
      fontFamily: 'monospace', fontSize: '19px', fontStyle: 'bold', color: '#ffe9a4',
    }).setOrigin(0.5);
    c.add(retry);
    this.tweens.add({ targets: retry, alpha: 0.25, duration: 700, yoyo: true, repeat: -1 });
    const menu = this.add.text(480, 392, 'or click here for Main Menu', {
      fontFamily: 'monospace', fontSize: '13px', color: '#8fb8a0',
    }).setOrigin(0.5).setInteractive({ useHandCursor: true });
    menu.on('pointerdown', () => { this.physics.world.resume(); this.scene.start('MenuScene'); });
    c.add(menu);
  }

  onLevelComplete() {
    if (this.levelComplete) return;
    this.levelComplete = true;
    this.physics.world.pause();
    audio.portal();
    const elapsedMs = Math.round(this.activeTime);
    SaveSystem.completeLevel(this.levelId, elapsedMs);
    const best = SaveSystem.bestTime(this.levelId);
    this.cameras.main.flash(700, 180, 120, 255);

    const c = this.add.container(0, 0).setScrollFactor(0).setDepth(1001);
    c.add(this.add.rectangle(480, 270, 960, 540, 0x070a18, 0.78));
    c.add(this.add.text(480, 158, 'LEVEL COMPLETE', {
      fontFamily: 'Georgia, serif', fontSize: '46px', fontStyle: 'bold', color: '#a4f8ff', stroke: '#1d2a5e', strokeThickness: 6,
    }).setOrigin(0.5));
    c.add(this.add.text(480, 226, `The portal accepts you. The Frontier grows…`, {
      fontFamily: 'monospace', fontSize: '14px', color: '#c9b8ff',
    }).setOrigin(0.5));
    c.add(this.add.text(480, 276, `Time: ${this.formatTime(elapsedMs)}    •    Best: ${this.formatTime(best)}`, {
      fontFamily: 'monospace', fontSize: '17px', color: '#ffe9a4',
    }).setOrigin(0.5));

    const makeBtn = (y, label, onClick) => {
      const bg = this.add.rectangle(480, y, 280, 42, 0x1a1430, 1).setStrokeStyle(1.5, 0x8a5cff, 0.8).setInteractive({ useHandCursor: true });
      const txt = this.add.text(480, y, label, { fontFamily: 'monospace', fontSize: '16px', color: '#c9b8ff' }).setOrigin(0.5);
      bg.on('pointerover', () => bg.setFillStyle(0x2a2050));
      bg.on('pointerout', () => bg.setFillStyle(0x1a1430));
      bg.on('pointerdown', () => { audio.uiSelect(); onClick(); });
      c.add([bg, txt]);
    };
    makeBtn(346, 'REPLAY LEVEL', () => { this.physics.world.resume(); this.restartLevel(); });
    makeBtn(400, 'MAIN MENU', () => { this.physics.world.resume(); this.scene.start('MenuScene'); });
  }

  formatTime(ms) {
    if (!ms && ms !== 0) return '--:--';
    const total = Math.floor(ms / 1000);
    const m = Math.floor(total / 60).toString().padStart(2, '0');
    const s = (total % 60).toString().padStart(2, '0');
    return `${m}:${s}`;
  }

  // ---------- Frame ----------

  update(time, delta) {
    if (this.paused || this.gameOver || this.levelComplete) return;
    this.activeTime += delta || 0;

    this.player.update(time);
    this.enemies.children.iterate((enemy) => enemy?.update(time, this.player));
    this.playerBullets.releaseIfExpired(1600);
    this.enemyBullets.releaseIfExpired(2200);

    // Out-of-bounds bullets
    const { width, height } = this.level;
    [this.playerBullets, this.enemyBullets].forEach((pool) => {
      pool.group.children.iterate((b) => {
        if (b?.active && (b.x < 0 || b.y < 0 || b.x > width || b.y > height)) pool.release(b);
      });
    });

    // Firing (hold SPACE, or LMB as an alternative) — direction from arrow-key aim
    const pointer = this.input.activePointer;
    if ((this.player.keys.fire.isDown || pointer.isDown) && !this.pauseOverlay) {
      const shot = this.player.tryFire(time, this.player.aimAngle);
      if (shot) {
        const muzzle = 20;
        this.playerBullets.fire(this.player.x + Math.cos(shot.angle) * muzzle, this.player.y + Math.sin(shot.angle) * muzzle, shot.angle, shot.speed, shot.damage);
      }
    }

    // Dash
    if (Phaser.Input.Keyboard.JustDown(this.player.keys.dash)) {
      this.player.tryDash(time);
    }

    // Portal entry
    if (this.portalActive) {
      const dist = Phaser.Math.Distance.Between(this.player.x, this.player.y, this.portal.x, this.portal.y);
      if (dist < 52) this.onLevelComplete();
    }

    // Cheap FPS readout — updates 2x per second
    this._fpsAccum += delta || 0;
    if (this._fpsAccum >= 500) {
      this._fpsAccum = 0;
      this.hud.fps.setText(`FPS ${Math.round(this.game.loop.actualFps || 0)}`);
    }

    this.updateHud();
  }
}

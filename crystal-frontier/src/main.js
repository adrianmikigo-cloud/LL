import Phaser from 'phaser';
import BootScene from './scenes/BootScene.js';
import MenuScene from './scenes/MenuScene.js';
import GameScene from './scenes/GameScene.js';
import { audio } from './systems/AudioSynth.js';

// Diagnostic switches (appended to the URL, e.g. ?audio=off or ?renderer=canvas):
//   ?audio=off      — disables all sound-effects (isolates Web Audio churn as the lag cause)
//   ?renderer=canvas|webgl — force a renderer (isolates WebGL pipeline problems)
const params = new URLSearchParams(window.location.search);
if (params.get('audio') === 'off') audio.setDisabled(true);
const rendererParam = (params.get('renderer') || '').toLowerCase();
const rendererType = rendererParam === 'canvas' ? Phaser.CANVAS : rendererParam === 'webgl' ? Phaser.WEBGL : Phaser.AUTO;

const config = {
  type: rendererType,
  parent: 'game',
  width: 960,
  height: 540,
  backgroundColor: '#0d1a10',
  roundPixels: true,
  pixelArt: true,      // pixel-art aesthetic: nearest-neighbor upscale, no smoothing
  antialias: false,    // cheaper: skip MSAA (already roundPixels)
  powerPreference: 'high-performance',
  physics: {
    default: 'arcade',
    arcade: {
      gravity: { y: 0 },
      debug: false,
    },
  },
  scale: {
    mode: Phaser.Scale.FIT,
    autoCenter: Phaser.Scale.CENTER_BOTH,
  },
  scene: [BootScene, MenuScene, GameScene],
};

new Phaser.Game(config);

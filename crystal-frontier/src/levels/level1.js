// Level 1 — "The Old Ruins"
// Layout (world 2600 x 1600):
//   FOREST (0–900)  → tutorial: movement + first shots, no enemies
//   RUINS  (900–1600) → first fight arena
//   CRYSTAL CLEARING (1600–2360) → 3-switch puzzle guarding the stone door
//   PORTAL CHAMBER (2360–2600) → portal behind the door (win condition)
export const LEVEL_1 = {
  id: 'level1',
  name: 'The Old Ruins',
  width: 2600,
  height: 1600,
  playerStart: { x: 190, y: 800 },

  // Colored zone bands painted as background in GameScene.createBackground()
  zones: [
    { type: 'forest', x: 0, width: 900 },
    { type: 'ruins', x: 900, width: 700 },
    { type: 'clearing', x: 1600, width: 1000 },
  ],

  // Dark rock border thickness around the whole world
  border: 46,

  // Visible colliders (decor + structure). type maps to texture in BootScene.
  // { kind: 'tree'|'rock'|'pillar', x, y, scale? }
  obstacles: [
    // Forest — scattered trees
    { kind: 'tree', x: 320, y: 420 }, { kind: 'tree', x: 520, y: 240 },
    { kind: 'tree', x: 700, y: 560 }, { kind: 'tree', x: 240, y: 1180 },
    { kind: 'tree', x: 480, y: 1330 }, { kind: 'tree', x: 760, y: 1250 },
    { kind: 'tree', x: 640, y: 880, scale: 0.85 }, { kind: 'tree', x: 130, y: 330, scale: 0.9 },
    { kind: 'rock', x: 380, y: 700 }, { kind: 'rock', x: 150, y: 950, scale: 0.8 },
    // Forest→ruins gate pillars
    { kind: 'pillar', x: 905, y: 640 }, { kind: 'pillar', x: 905, y: 960 },
    // Ruins — broken columns
    { kind: 'pillar', x: 1080, y: 420 }, { kind: 'pillar', x: 1080, y: 1200 },
    { kind: 'pillar', x: 1330, y: 620 }, { kind: 'pillar', x: 1330, y: 1010 },
    { kind: 'pillar', x: 1500, y: 300, scale: 0.9 }, { kind: 'pillar', x: 1500, y: 1320, scale: 0.9 },
    { kind: 'rock', x: 1210, y: 800, scale: 1.2 }, { kind: 'rock', x: 1450, y: 800, scale: 0.9 },
    // Clearing — crystal clusters (solid ground crystals)
    { kind: 'crystal', x: 1720, y: 1060 }, { kind: 'crystal', x: 2080, y: 330 },
    { kind: 'crystal', x: 2250, y: 700, scale: 1.3 }, { kind: 'crystal', x: 1760, y: 250, scale: 0.8 },
    // Portal chamber framing
    { kind: 'pillar', x: 2470, y: 560 }, { kind: 'pillar', x: 2470, y: 1040 },
  ],

  // Non-colliding decor drawn on the ground (flowers, grass, ground crystals)
  decor: [
    { kind: 'flower', x: 300, y: 620 }, { kind: 'flower', x: 610, y: 700 }, { kind: 'flower', x: 420, y: 1010 },
    { kind: 'flower', x: 840, y: 420 }, { kind: 'flower', x: 200, y: 720, }, { kind: 'flower', x: 660, y: 1150 },
    { kind: 'ground_crystal', x: 1700, y: 500 }, { kind: 'ground_crystal', x: 1950, y: 840 },
    { kind: 'ground_crystal', x: 2200, y: 1080 }, { kind: 'ground_crystal', x: 1850, y: 1310 },
    { kind: 'ground_crystal', x: 2300, y: 420 },
  ],

  enemies: [
    { type: 'guard', x: 1150, y: 800 },
    { type: 'guard', x: 1450, y: 500 },
    { type: 'shooter', x: 1350, y: 1050 },
    { type: 'guard', x: 1980, y: 800 },
    { type: 'shooter', x: 2130, y: 540 },
    { type: 'shooter', x: 2130, y: 1080 },
  ],

  pickups: [
    { kind: 'ammo', x: 330, y: 880 },     // free rifle ammo early
    { kind: 'health', x: 700, y: 800 },   // in the woods
    { kind: 'ammo', x: 1250, y: 660 },    // ruins reward
    { kind: 'health', x: 1480, y: 950 },  // ruins reward
    { kind: 'ammo', x: 1900, y: 1150 },   // clearing
    { kind: 'health', x: 2150, y: 300 },  // clearing
  ],

  // 3 switches hidden around the crystal clearing — all on → stone door opens
  switches: [
    { x: 1730, y: 430 },
    { x: 1710, y: 1230 },
    { x: 2280, y: 850 },
  ],

  // Stone door sealing the portal chamber (x=2360, passage y 620–980)
  door: { x: 2365, y: 800, width: 64, height: 380 },

  // Fixed wall segments above/below the door so it can't be bypassed
  doorFrameWalls: [
    { x: 2365, y: 330, width: 64, height: 640 },  // top segment (0–650)
    { x: 2365, y: 1270, width: 64, height: 640 }, // bottom segment (950–1600)
  ],

  portal: { x: 2525, y: 800 },

  // Floating hint texts (world-space) guiding new players
  hints: [
    { x: 250, y: 730, text: 'WASD / Arrows — move' },
    { x: 400, y: 950, text: 'Arrows — aim   •   SPACE — shoot   •   1 / 2 — weapons   •   Shift — dash' },
    { x: 1150, y: 300, text: 'The ruins are not empty…' },
    { x: 1900, y: 800, text: 'Three ancient switches seal the door' },
  ],

  objectiveStart: 'Explore the old ruins',
};

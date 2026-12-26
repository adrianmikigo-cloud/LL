// Enemy definitions — data-driven AI behaviour params.
// ai: 'chase' = run at player & melee | 'ranged' = keep distance & shoot
export const ENEMIES = {
  guard: {
    id: 'guard',
    name: 'Ruin Guard',
    texture: 'guard',
    maxHp: 45,
    speed: 165,
    damage: 14,
    ai: 'chase',
    aggroRange: 540,
    attackRange: 52,
    attackCooldownMs: 1000,
    score: 100,
  },
  shooter: {
    id: 'shooter',
    name: 'Crystal Acolyte',
    texture: 'shooter',
    maxHp: 30,
    speed: 120,
    damage: 9,
    ai: 'ranged',
    aggroRange: 640,
    preferredRange: 330,
    attackCooldownMs: 1700,
    bulletSpeed: 420,
    score: 150,
  },
};

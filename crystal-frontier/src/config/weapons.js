// Weapon definitions — data-driven so Phase 1+ can add weapons without touching Player code.
// ammo: Infinity = unlimited (pistol). cooldownMs between shots.
export const WEAPONS = {
  pistol: {
    id: 'pistol',
    name: 'Pistol',
    damage: 14,
    cooldownMs: 180,
    bulletSpeed: 720,
    ammo: Infinity,
    sound: 'shoot',
    spreadDeg: 2.5,
    auto: false, // semi-auto feel via cooldown, but holding LMB still works
  },
  rifle: {
    id: 'rifle',
    name: 'Energy Rifle',
    damage: 30,
    cooldownMs: 110,
    bulletSpeed: 950,
    ammo: 30,
    sound: 'rifleShot',
    spreadDeg: 1.2,
    auto: true,
  },
};

export const WEAPON_ORDER = ['pistol', 'rifle'];

# New content (v1.2)

New general's powers, heroes, super units, experimental weapons, game modes and a playable Soviet
faction. Everything is game data only, so it runs in both the full release and the clean-install mod
(`tools/make-retail-mod.py`) on the original Zero Hour 1.04 exe. New models, new UI layouts and engine
changes are out of scope: new units reuse retail models, textures, voices and button icons.

Every edited line carries `; Reforged @content <feature>`; new blocks sit at the end of each file under
`; ==== Reforged content: <feature> ====`. New names start with `Reforged_` (the Soviet faction: `Sov_`).
The scripts that made each change are in `tools/content/` (each was run once, on top of the one before).

**Status: static checks only, not tested in a game yet.** See "Verification" at the end.

The skirmish AI does not use any of the new content: its build orders and power use come from EA's
binary `SkirmishScripts.scb`, which is unchanged. The new content is for human players.

## Retail exe rules followed

- The retail exe reads only `Data\INI\<Kind>.ini` for every kind except objects (EA source,
  `GameEngine.cpp`: `initSubsystem(..., "Data\\INI\\Weapon.ini")`; only `TheThingFactory` reads the
  `Data\INI\Object` folder). New weapons, sciences, powers, buttons and command sets are therefore in
  the main files, not in `Weapon\*.ini`-style folders. `Science.ini` and `SpecialPower.ini` are new in
  `mod/`: they are the untouched retail files plus the additions.
- Special power types are a fixed engine list. A new power reuses a type that no other power of that
  faction uses, because the shortcut bar and `Object::getSpecialPowerModule` look powers up by type.
- Every field and module used exists in retail data of the same block type
  (`tools/check-retail-fields.py`), and every name a changed line refers to exists
  (`tools/check-ini-refs.py`).

## 1. General's powers

All three are Rank 3 powers for 1 general's point. They are in the general's promotion screen, on the
Command Center and in the general's power bar on the left. Base faction and its three generals get them.

| Power | Faction | What it does | Cooldown | Engine type |
|---|---|---|---|---|
| Humvee Drop | USA, Superweapon, Laser, Air Force | A cargo plane drops 2 Humvees (that general's own Humvee) by parachute | 5:00 | `SPECIAL_TANK_PARADROP` (used in retail only by the China Tank General) |
| Napalm Strike | China, Tank, Infantry, Nuke | 5 MiGs fire napalm missiles at the target (Black Napalm upgrade applies) | 6:00 | `SPECIAL_NAPALM_STRIKE` (retail) |
| Tunnel Ambush | GLA, Toxin, Demolition, Stealth | 4 RPG Troopers and 2 Rebels fade in at the target, like Rebel Ambush | 5:00 | `SPECIAL_TERROR_CELL` (no retail command center uses it) |

Why these: Rank 3 gives a choice next to the existing powers instead of a straight upgrade.
- Humvee Drop: a fast, mobile counterpart to the Paradrop's Rangers (2 Humvees cost $1400 at the War
  Factory; Paradrop 1 gives 5 Rangers for the same point). No passengers.
- Napalm Strike: the module, MiG strike and button were already on every China Command Center in
  retail, but the science was "not purchasable" (EA note: "left in to allow for use in solo missions").
  It is now purchasable; cooldown cut from 10:00 to 6:00 for a Rank 3 power.
- Tunnel Ambush: Rebel Ambush gives anti-infantry rebels; this gives an anti-vehicle squad.

Shortcut bar: USA now shows 11 buttons (was 10; the Superweapon General already shows 11 in the same
window). The Laser and Air Force generals' bars are full (11), so Humvee Drop is only on their Command
Center and promotion screen there.

Test: reach Rank 3 in a skirmish with each faction, buy the power, fire it from the Command Center and
from the bar on the left; check the icon, tooltip and cooldown.

Files: `Science.ini`, `SpecialPower.ini`, `ObjectCreationList.ini`, `CommandButton.ini`,
`CommandSet.ini`, `PlayerTemplate.ini`, the 12 Command Center objects, `generals.csf` (13 labels).

## Verification

Static only, no game run here (no Windows or game install in this environment):
- `python tools/check-retail-fields.py`: 0 problems (fields and modules all occur in retail data).
- `python tools/check-ini-refs.py`: only the 2 known map.ini references from before.
- `python tools/make-retail-mod.py v1.2`: the .big round-trips byte for byte.

To test in game, see the checklist under each section.

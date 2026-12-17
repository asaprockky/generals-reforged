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

## 2. Heroes

Colonel Burton, Black Lotus and Jarmen Kell (and every general's copy of them) now start at
**Veteran** rank, using the same module as China's Red Guard Training (`VeterancyGainCreate`). Each also
gets one perk with a retail module:

| Hero | Perk | Module |
|---|---|---|
| Colonel Burton (USA, Superweapon, Laser, Air Force) | Detects stealthed units in his sight range (150) | `StealthDetectorUpdate` |
| Black Lotus (China, Tank, Infantry, Nuke) | Heals 2 HP per second after 10 s without damage | `AutoHealBehavior` |
| Jarmen Kell (GLA, Toxin) | Detects stealthed units in his sight range (200) | `StealthDetectorUpdate` |
| Jarmen Kell (Demolition, Stealth) | Heals 2 HP per second after 10 s without damage (these two already detect stealth in retail) | `AutoHealBehavior` |

The Infantry General's Black Lotus already started at Veteran in retail, so she only gets the perk.
Why: heroes cost $1500 and are often lost to one tank shell before they matter; a head start and a
scouting or survival perk makes them worth their price without changing what they do.

Test: build each hero, check the Veteran chevron, park Burton or Kell next to a stealthed unit (GLA
Rebel with camouflage, Black Lotus) and check it is revealed; damage Black Lotus and wait.

## 3. Super units

One per faction, **one at a time** (`MaxSimultaneousOfType = 1`), full clones of a retail unit (retail
model, voice, upgrades), so each general's copy keeps that general's upgrades.

| Unit | Faction (generals) | Built at | Needs | Cost / time | Stats vs. the unit it is based on |
|---|---|---|---|---|---|
| Comanche Gunship | USA, Superweapon, Laser, Air Force | Airfield (button 5) | Airfield, Strategy Center | $2500 / 30 s | Comanche $1500: health 220 → 380, rocket pods without the upgrade |
| Overlord Fortress | China, Nuke | Command Center (button 11) | War Factory, Propaganda Center | $3000 / 30 s | Overlord $2000: health 1100 → 1500, built-in Propaganda Tower aura (heals 1 %/s in 150 range, 2 % with Subliminal Messaging, also heals itself, as the Emperor's); can still add a Battle Bunker or Gattling Cannon |
| Marauder Warlord | GLA, Toxin, Demolition | Command Center (button 3) | Arms Dealer, Palace | $2400 / 25 s | Marauder $800: health 500 → 900, fires the fully salvaged twin cannon from the start |

Where they are built: China's War Factory and GLA's Arms Dealer have all 14 buttons in use, and moving
an upgrade button elsewhere would stop the skirmish AI from researching it. The Command Center already
builds vehicles (dozer / worker), so it builds these two.

Not included, and why:
- Tank General: the Emperor is already the Tank General's Overlord with a built-in Propaganda Tower.
  Infantry General: no Overlord. Stealth General: no Marauder.
- "Bunker and Gattling at once" on one Overlord: the Overlord holds one add-on (one rider slot,
  `OverlordContain Slots = 1`), and the add-ons are separate objects. The Fortress gets the Propaganda
  Tower built in instead, so it has two of the three.
- The Marauder Warlord shows the plain turret until it picks up salvage: the turret model is picked by
  the salvage level, which only crates set.

Test: build each, check the cost, limit (button greys out with one alive), the rocket pods / aura / twin
cannon, and that the Fortress can buy the Bunker or Gattling.

## 4. Experimental weapons

One per faction, built from retail weapons, models and effects.

| Unit | Faction (generals) | Built at | Needs | Cost | How it works |
|---|---|---|---|---|---|
| Laser Crusader | USA, Superweapon | War Factory (button 12) | War Factory, Strategy Center | $1200 / 12 s | The Laser General's laser tank (its model and `Lazr_CrusaderTankGun`), given to the two USA sides that never had it. Uses the normal Crusader's drone upgrades. |
| EMP Trooper | China, Tank, Infantry, Nuke | Barracks (button 5) | Barracks, Propaganda Center | $450 / 8 s | Tank Hunter whose rockets do `SUBDUAL_VEHICLE` damage (260 per hit, every 2 s) instead of normal damage. That fills a vehicle's subdual meter, the ECM Tank's and Microwave Tank's mechanic: 2 hits disable a Crusader or Battlemaster (cap 480–500), 4 an Overlord (cap 1000). The meter drains at 100 per second, so the tank recovers a few seconds later. No damage to infantry, aircraft or buildings (their armor takes 0 % subdual damage). |
| Toxin Rocket Buggy | GLA, Toxin, Demolition, Stealth | Command Center (button 9; Toxin 4; Stealth 3) | Arms Dealer, Palace | $1200 / 12 s | Rocket Buggy ($900) whose 6 rockets each leave a small toxin field where they land (`ProjectileDetonationOCL = OCL_PoisonFieldSmall`, the Toxin Shell field, the same mechanic as the Inferno Cannon's firewall). AP Rockets still apply. |

Not included, and why:
- China "microwave artillery": the China War Factory has no free button (see super units), and the
  Microwave Tank's beam is drawn by its own model's bones. The EMP Trooper gives China the same idea
  (disable vehicles from range) from the Barracks.
- Laser General: already has the laser tank. Air Force General: has no tanks. 
- The GLA Arms Dealer has no free button, so the Toxin Rocket Buggy is built at the Command Center.

Test: build each; check the Laser Crusader hits instantly, two EMP Troopers stop a tank for a few
seconds and ignore infantry, and the Toxin Buggy's rockets leave green fields that hurt infantry.

## 5. Game modes

New starting money choices in the Skirmish and LAN setup screens: **$2,000** (low money: every
dollar counts), **$100,000** and **$1,000,000** (build everything, superweapon battles), next to
retail's $5,000 / $10,000 (default) / $20,000 / $50,000. They come from `MultiplayerStartingMoneyChoice`
blocks in `Data\INI\Multiplayer.ini` (the file is new in `mod/`: the retail file plus three blocks).

Not possible here, and why: superweapons-only, a 10-minute no-rush and infantry-only games need map
files whose scripts (made in WorldBuilder) enforce the rule, for example by blocking build buttons
for 10 minutes. Map files are binary; nothing here can write one and check it loads, and a broken map
can crash the map list. A `map.ini` override would change the normal map for everyone instead of adding
a variant. The retail setup screen's own "Limit Superweapons" option still works.

Test: Skirmish and Network setup: open the starting money list, pick $1,000,000, start, check the money.

## 6. Soviet faction (playable)

**Soviet Union** is a new side in the Skirmish and LAN faction list. It was parked before because the
faction generator wrote each INI kind to its own folder (`Data\INI\Weapon\*.ini`, ...), which the
Reforged engine reads but the retail exe does not. `tools/factiongen/build.py` now writes every kind into
its main file (see `tools/factiongen/README.md`), so the side loads on the retail exe too. The faction is
generated from `tools/factiongen/specs/soviet.py`; rerun `python tools/factiongen/build.py soviet` and
`python tools/factiongen/merge_strings.py` after editing the spec.

Art is placeholder: every unit and building is a full clone of a retail China block (the hero: GLA's
Jarmen Kell), in Soviet red (`PreferredColor R:200 G:16 B:16`; house color only, textures are retail).
The side uses China's control bar art (a cloned `ControlBarScheme` with `Side Soviet`, because the game
picks the control bar by side name), China's load and score screens, China's upgrades, and China's
general's promotion tree and powers (the side has `SCIENCE_CHINA`, and its Command Center is China's,
so it also gets the new Napalm Strike).

| Soviet | Based on | Cost | Changed |
|---|---|---|---|
| Headquarters, Power Station, Barracks, Supply Depot, Tank Factory, Airfield, Political Office, Bunker, Flak Gun, Missile Silo | China Command Center, Power Plant, Barracks, Supply Center, War Factory, Airfield, Propaganda Center, Bunker, Gattling Cannon, Nuclear Missile | retail | names; build buttons and prerequisites point at Soviet buildings |
| Construction Truck, Supply Truck | China Dozer, Supply Truck | retail | |
| Conscript | Red Guard | $250 (was $300) | cheaper, trained in pairs like the Red Guard |
| Anti-Tank Team | Tank Hunter | retail | |
| Red Army Sniper (hero, one at a time) | Jarmen Kell | $1500 | starts at Veteran and detects stealth (section 2); needs Barracks + Political Office |
| T-34/85 | Battlemaster | $700 (was $800), 9 s (was 10 s) | cheaper, faster to build |
| IS-2 Heavy Tank | Overlord | $1800 (was $2000) | health 1100 → 1150; keeps the three add-ons |
| Katyusha | Inferno Cannon | retail | |
| Flak Tank | Gattling Tank | retail | |
| Troop Truck | Troop Crawler | retail | comes with Conscripts |
| Flame Tank | Dragon Tank | retail | |
| Yak Fighter | MiG | retail | |

Not in the Soviet roster: Hacker, Black Lotus (the Sniper takes her button), Listening Outpost, ECM Tank,
Nuke Cannon, Helix, Internet Center, Speaker Tower, and the Overlord Fortress (its button is removed from the
Soviet Headquarters). Their build buttons are dropped automatically when the China command sets are cloned.

Limits, and why:
- **Human players only.** The skirmish AI's build orders and attacks come from EA's `SkirmishScripts.scb`,
  which has scripts only for the retail sides. An AI player given the Soviet side becomes a player with no
  scripts and does nothing (`Player::initFromDict` in EA's source). Choosing **Random** for an AI slot can
  pick the Soviet side; pick a faction for AI players.
- No Soviet EVA voice or unit voices: units use the voices of the unit they are cloned from.
- Every player in a LAN game needs the same mod (this was already true).

Test: Skirmish, pick Soviet Union for yourself against a China AI: build every building and unit, buy
upgrades, reach Rank 1/3/5 and buy and fire general's powers, check the control bar art and the score screen.

## Verification

Static only: there is no Windows or Zero Hour install here, so **nothing was run in the game**.
- `python tools/check-retail-fields.py`: 0 problems. Every field, module and nested block in `mod/`
  occurs in a retail block of the same kind (the retail exe stops at startup on unknown ones). The few
  that retail data never uses are checked by hand against EA's source and listed in the script's `ALLOW`.
- `python tools/check-ini-refs.py`: every object, weapon, OCL, upgrade, science, special power, command
  set, button and button image named on a changed line exists. Only the 2 known `map.ini` references
  from before remain (`EnglishTVStatioCommandSet`, a retail typo on two campaign maps).
- `python tools/check-blocks.py` (new): no new name defined twice, no module tag used twice in an
  object, command set slots in range, 82 of 128 upgrades used, every new label in `generals.csf`. One
  known old finding: `OBJECT:GLAStatue` on campaign map MD_CHI03 has no string (shows as a missing label).
- `python tools/make-retail-mod.py v1.2`: 150 files, the .big round-trips byte for byte.

What only a game test can show: balance, whether the AI copes with the new player units, whether the
Overlord Fortress and Marauder Warlord leave the Command Center cleanly at their size, how the EMP
Trooper's subdual damage feels, and the Soviet control bar and screens.

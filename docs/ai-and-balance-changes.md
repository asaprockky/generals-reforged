# AI and balance changes

Data-only changes, so they work in both the full release and the clean-install mod
(`tools/make-retail-mod.py`) on the original Zero Hour 1.04 exe. Every changed line carries
`; Reforged @ai AI-0x was <old>` or `; Reforged @balance BAL-0x was <old>`.

Two files are new in `mod/`: `Data/INI/Default/AIData.ini` and `Data/INI/Locomotor.ini`. Both are
the untouched retail 1.04 files (taken from the `GameFilesOriginalZH` folder of
TheSuperHackers/GeneralsGamePatch, which matches our retail baseline) with only the lines below changed.
The retail stub `Data/INI/AIData.ini` is not replaced; the engine loads `Default/AIData.ini` first.

Where a change follows a documented change of the community GeneralsGamePatch project, its number is
given (`GP #nnnn`, file `Patch104pZH/Design/Changes/v1.0/nnnn_*.yaml` in that repo). Several are
deliberately smaller than the GamePatch version, to keep the game close to what players know.

**Status: static checks only, not tested in a game yet.** See "Verification" at the end.

## AI

What can change on the data side: the settings in `AIData.ini` (economy, rebuild timing, how far AI
units react while guarding, which general's powers the AI buys). The AI's build orders and attack waves
come from EA's skirmish script file (`SkirmishScripts.scb`), which is a binary WorldBuilder file. No
safe tool here can edit and verify it, so it is unchanged.

| ID | Setting | Old | New | Why |
|---|---|---|---|---|
| AI-01 | `Wealthy` (money at which the AI builds teams and buildings twice as fast) | 7000 | 4000 | The AI often sits on $5000+ without spending it. It now switches to its fast build rate sooner. Easy AI rarely gets this rich, so it mostly affects Normal and Brutal. |
| AI-02 | `RebuildDelayTimeSeconds` | 30 | 20 | Destroyed or captured AI buildings are rebuilt 10 s sooner, so a raid hurts the AI less. |
| AI-03 | `GuardInnerModifierAI` / `GuardOuterModifierAI` | 1.1 / 1.333 | 1.4 / 1.8 | AI units guarding an area only reacted to enemies just past their sight range (humans' own units use 1.8 / 2.2). Artillery and snipers could hit AI defenders from just outside that ring. Also applies to AI players in campaign missions. |
| AI-04 | `ResourceGatherersHard` (Brutal only) | China, Tank, Infantry, Nuke: 2; GLA, Demo, Stealth, Toxin: 5 | 3; 6 | One more supply truck or worker per supply center for Brutal AI, for a faster economy. Easy and Normal unchanged. USA stays at 2 (Chinooks already fill a supply center). |
| AI-05 | Skill sets: Carpet Bomb science | `SCIENCE_ChinaCarpetBomb` | China: `Early_SCIENCE_ChinaCarpetBomb`, Infantry: same, Nuke: `Nuke_SCIENCE_ChinaCarpetBomb` | Retail AI bug. China (skill set 2), Infantry General (both sets) and Nuke General (set 2) bought the rank-5 carpet bomb science, which only the Tank General's Command Center uses. The point was wasted and the AI never got a carpet bomb. Now they buy their own general's carpet bomb. |

Not changed on purpose: `MaxRetaliationDistance` and `RetaliationFriendsRadius` look like AI settings,
but in the engine they only apply to human players' units (`ActiveBody::shouldRetaliateAgainstAggressor`).

## Balance

### China

| ID | Unit | Old | New | Why |
|---|---|---|---|---|
| BAL-01 | Battlemaster speed (`BattleMasterLocomotor`, also Tank General) | 25 (damaged 25) | 30 (30) | China tanks are much slower than USA and GLA tanks, which makes them easy to kite and slow to defend. GP #1815. Nuke General's tanks have their own faster locomotors and are unchanged. |
| BAL-01 | Battlemaster with Nuclear Tanks (`NuclearBattleMasterLocomotor`) | 35 (damaged 32) | 40 (35) | Keeps the upgrade's speed gain. GP #1815. |
| BAL-02 | Overlord and Tank General Emperor speed (`OverlordLocomotor`) | 20 | 25 | Same reason; the Overlord was the slowest tank in the game. GP #1813, #1854 (speed only; their turn rate and acceleration changes are left out). |
| BAL-02 | Overlord/Emperor with Nuclear Tanks (`NuclearOverlordLocomotor`) | 30 | 35 | Keeps the upgrade's speed gain. GP #1813. |
| BAL-03 | Hacker build time (China, Tank, Nuke, Infantry, Boss) | 20 s | 15 s | Hackers took a long time to pay back their cost. GP #769. |
| BAL-04 | Tank General Hacker cost | $780 | $625 | Every other Hacker costs $625; the Tank General paid 25% more for the same unit. GP #768. |
| BAL-05 | MiG reload before Black Napalm (`NapalmMissileWeapon`, `Nuke_MiGMissileWeapon`) | 8 s | 6 s | Un-upgraded MiGs spent most of their time on the airfield. Upgraded reload (2 s) is unchanged. GP #751 goes to 4 s; 6 s is the smaller step. |

### USA

| ID | Unit | Old | New | Why |
|---|---|---|---|---|
| BAL-06 | Sentry Drone cost: USA, Laser, Boss / Air Force / Superweapon | $800 / $850 / $1000 | $700 / $800 / $850 | The Sentry Drone was rarely worth building compared to a $700 Humvee. GP #1162. |
| BAL-07 | Sentry Drone gun damage (`SentryDroneGun`) | 8 per shot (40/s) | 10 per shot (50/s) | Matches a veteran-0 Humvee machine gun. GP #1162. |
| BAL-08 | Paladin Composite Armor bonus (USA, Laser, Superweapon, Boss) | +100 HP | +200 HP | The Crusader already gets +200 HP from the same upgrade; the Paladin got half. GP #777. |
| BAL-09 | Comanche armor (`ComancheArmor`, not the Air Force General's) | small arms 120%, Gattling 120%, explosion 130%, infantry missiles 120% | 110%, 110%, 115%, 110% | Comanches died very fast to Quad Cannons, Gattlings and rocket infantry. GP #1530 sets all to 100%; this goes halfway. Countermeasures armor unchanged. |
| BAL-10 | Hold the Line battle plan armor (all four Strategy Centers) | damage x0.9 (11% tougher) | x0.8333 (20% tougher) | Search and Destroy was almost always the better plan. GP #1554. |

### GLA

| ID | Unit | Old | New | Why |
|---|---|---|---|---|
| BAL-11 | Scud Storm with Anthrax Beta (`ScudStormDamageWeaponUpgraded`) secondary damage | 200 | 175 | An upgraded Scud Storm could wipe out a full-health superweapon or a whole base cluster in one strike. GP #2002. |
| BAL-11 | Toxin General Scud Storm with Anthrax Gamma (`Chem_ScudStormDamageWeaponGamma`) primary damage | 550 | 500 | Same reason; still stronger than Anthrax Beta. GP #2002. |

## Verification

- Every edit was applied by a script that checks the block and the old value first (each matched
  exactly the expected number of lines).
- Only values changed. Every key already exists in the retail files, so the original exe's INI
  parser accepts them; the science names in AI-05 exist in retail `Science.ini`.
- AI-05 was found and checked with a simulation of the engine's science purchase loop
  (`AIPlayer::doUpgradesAndSkills` in EA's source): every AI skill set now only buys sciences in its
  own general's promotion menu, and no point is left unspent at rank 5.
- `tools/check-ini-refs.py` (with the retail INI as baseline): no new unresolved references.
- The `.big` archive round-trips byte for byte (`tools/make-retail-mod.py` verify step).
- **Not tested in a game.** Things to check first: Brutal AI with China and GLA (economy, does it use
  the carpet bomb), Battlemaster/Overlord movement in groups, Sentry Drone and Paladin in a fight.

Online and LAN: these change game rules, so every player needs the same version of the mod.

"""Content 02: hero perks and one super unit per faction.

Heroes (Colonel Burton, Black Lotus, Jarmen Kell and each general's copy) now start at Veteran
(VeterancyGainCreate, as China's Red Guard Training does) and get one perk each.

Super units are full clones of retail units (retail models), limited to one at a time:
  USA   Comanche Gunship  (Airfield)        base, Superweapon, Laser, Air Force
  China Overlord Fortress (Command Center)  base, Nuke (the Tank General has the Emperor, Infantry none)
  GLA   Marauder Warlord  (Command Center)  base, Toxin, Demolition (the Stealth General has no Marauder)
China's War Factory and GLA's Arms Dealer have no free button (14 of 14 used), so those two super
units are built at the Command Center, which already builds vehicles (the dozer / worker).
Run once: python tools/content/02_heroes_super_units.py
"""
import re

from lib import Tree, INI, clone_object, clone_block

t = Tree("super-units")
CS = f"{INI}/CommandSet.ini"
CB = f"{INI}/CommandButton.ini"
NEW_OBJECTS = f"{INI}/Object/Reforged_Content.ini"
objects = []

# ------------------------------------------------------------------------------------------ heroes
VET = """
  Behavior = VeterancyGainCreate ModuleTag_RF_Veteran {tag}
    StartingLevel = VETERAN
  End"""
DETECT = """
  Behavior = StealthDetectorUpdate ModuleTag_RF_Detector {tag}
    DetectionRate   = 500
    CanDetectWhileGarrisoned  = No
    CanDetectWhileContained   = No
  End"""
HEAL = """
  Behavior = AutoHealBehavior ModuleTag_RF_SelfHeal {tag}
    HealingAmount     = 2
    HealingDelay      = 1000 ; msec
    StartHealingDelay = 10000 ; wait this long after being damaged
    StartsActive      = Yes
  End"""
HEROES = {
    "AmericaInfantryColonelBurton": DETECT, "SupW_AmericaInfantryColonelBurton": DETECT,
    "Lazr_AmericaInfantryColonelBurton": DETECT, "AirF_AmericaInfantryColonelBurton": DETECT,
    "ChinaInfantryBlackLotus": HEAL, "Tank_ChinaInfantryBlackLotus": HEAL,
    "Infa_ChinaInfantryBlackLotus": HEAL, "Nuke_ChinaInfantryBlackLotus": HEAL,
    "GLAInfantryJarmenKell": DETECT, "Chem_GLAInfantryJarmenKell": DETECT,
    "Demo_GLAInfantryJarmenKell": DETECT, "Slth_GLAInfantryJarmenKell": DETECT,
}
PERKS = {}
for hero, perk in HEROES.items():
    text = t.idx.get("Object", hero)
    vet = "" if "VeterancyGainCreate" in text else VET  # the Infantry General's Black Lotus already starts Veteran
    if perk is DETECT and "StealthDetectorUpdate" in text:
        perk = HEAL  # the Demolition General's Jarmen Kell already detects stealth
    assert not (perk is HEAL and "AutoHealBehavior" in text), hero
    PERKS[hero] = "detects stealth" if perk is DETECT else "heals itself"
    t.insert_before_end("Object", hero, (vet + perk).format(tag=t.tag("hero perk")))

# ------------------------------------------------------------------------------- USA Comanche Gunship
USA = [  # prefix, airfield command set
    ("", "AmericaAirfieldCommandSet"), ("SupW_", "SupW_AmericaAirfieldCommandSet"),
    ("Lazr_", "Lazr_AmericaAirfieldCommandSet"), ("AirF_", "AirF_AmericaAirfieldCommandSet"),
]
for pre, airfield in USA:
    src = f"{pre}AmericaVehicleComanche"
    name = f"Reforged_{pre}AmericaVehicleComancheGunship"
    text, btn = clone_object(t, dict(
        clone=src, name=name, display="Comanche Gunship",
        set=dict(BuildCost=2500, BuildTime=30, MaxSimultaneousOfType=1),
        body=dict(MaxHealth="380.0", InitialHealth="380.0"),
        prerequisites=[f"Object = {pre}AmericaAirfield", f"Object = {pre}AmericaStrategyCenter"],
        button=dict(type="UNIT_BUILD", label="Comanche &Gunship",
                    tooltip="Super unit, one at a time. Armored Comanche with rocket pods as standard. \n \n Strong against: Vehicles, Infantry \n Weak against: Anti-air"),
    ))
    # Rocket pods as standard: the no-upgrade weapon set gets the rocket pod tertiary weapon.
    pods = re.search(r"Conditions\s*=\s*PLAYER_UPGRADE.*?TERTIARY\s+(\S+)", text, re.S).group(1)
    text, n = re.subn(r"(Conditions\s*=\s*None\s*\r?\n(?:(?!\s*End).*\r?\n)*?\s*Weapon\s*=\s*TERTIARY\s+)NONE",
                      lambda m: m.group(1) + pods + " ; Reforged: rocket pods as standard", text, count=1)
    assert n == 1, name
    objects.append(text)
    t.append(CB, btn)
    t.set_slot(airfield, 5, f"Command_Construct{name}")

# ------------------------------------------------------------------------------- China Overlord Fortress
PROP = """
  Behavior        = PropagandaTowerBehavior ModuleTag_RF_Propaganda {tag}
    Radius                = 150.0
    DelayBetweenUpdates   = 2000 ; in milliseconds
    HealPercentEachSecond = 1%
    PulseFX               = FX_OverlordPropagandaTowerPropagandaPulse
    UpgradeRequired       = Upgrade_ChinaSubliminalMessaging
    UpgradedHealPercentEachSecond = 2%
    UpgradedPulseFX       = FX_OverlordPropagandaTowerSubliminalPulse
    AffectsSelf           = Yes
  End"""
CHINA = [  # prefix, Command Center command sets
    ("", ["ChinaCommandCenterCommandSet", "ChinaCommandCenterCommandSetUpgrade"]),
    ("Nuke_", ["Nuke_ChinaCommandCenterCommandSet", "Nuke_ChinaCommandCenterCommandSetUpgrade"]),
]
for pre, cc_sets in CHINA:
    src = f"{pre}ChinaTankOverlord"
    name = f"Reforged_{pre}ChinaTankOverlordFortress"
    src_set = re.search(r"^\s*CommandSet\s*=\s*(\S+)", t.idx.get("Object", src), re.M).group(1)
    new_set = f"Reforged_{pre}ChinaTankOverlordFortressCommandSet"
    slots = t.slots(src_set)
    assert slots.pop(5) == "Command_UpgradeChinaOverlordPropagandaTower", src_set
    t.append(CS, f"CommandSet {new_set}\n" + "\n".join(f"  {k} = {v}" for k, v in sorted(slots.items())) + "\nEnd")
    text, btn = clone_object(t, dict(
        clone=src, name=name, display="Overlord Fortress", command_set=new_set,
        set=dict(BuildCost=3000, BuildTime=30, MaxSimultaneousOfType=1),
        body=dict(MaxHealth="1500.0", InitialHealth="1500.0"),
        prerequisites=[f"Object = {pre}ChinaWarFactory", f"Object = {pre}ChinaPropagandaCenter"],
        add=PROP.format(tag="; Reforged: built-in Propaganda Tower, like the Emperor"),
        button=dict(type="UNIT_BUILD", label="Overlord &Fortress",
                    tooltip="Super unit, one at a time. Overlord with a built-in Propaganda Tower; add a Battle Bunker or Gattling Cannon. \n \n Requires: War Factory, Propaganda Center"),
    ))
    objects.append(text)
    t.append(CB, btn)
    for s in cc_sets:
        t.set_slot(s, 11, f"Command_Construct{name}")

# ------------------------------------------------------------------------------- GLA Marauder Warlord
GLA = [  # prefix, Command Center command sets
    ("", ["GLACommandCenterCommandSet"]),
    ("Chem_", ["Chem_GLACommandCenterCommandSet"]),
    ("Demo_", ["Demo_GLACommandCenterCommandSet", "Demo_GLACommandCenterCommandSetUpgrade"]),
]
for pre, cc_sets in GLA:
    src = f"{pre}GLATankMarauder"
    name = f"Reforged_{pre}GLATankMarauderWarlord"
    text, btn = clone_object(t, dict(
        clone=src, name=name, display="Marauder Warlord",
        set=dict(BuildCost=2400, BuildTime=25, MaxSimultaneousOfType=1),
        body=dict(MaxHealth="900.0", InitialHealth="900.0"),
        prerequisites=[f"Object = {pre}GLAArmsDealer", f"Object = {pre}GLAPalace"],
        button=dict(type="UNIT_BUILD", label="Marauder &Warlord",
                    tooltip="Super unit, one at a time. Heavy Marauder with the fully salvaged twin cannon from the start. \n \n Requires: Arms Dealer, Palace"),
    ))
    # Fully salvaged gun from the start, at every salvage level.
    text, n = re.subn(r"(Weapon\s*=\s*PRIMARY\s+)(\w*MarauderTankGun)(UpgradeOne)?(\s)",
                      lambda m: m.group(1) + m.group(2) + "UpgradeTwo" + m.group(4), text)
    assert n == 2, (name, n)
    objects.append(text)
    t.append(CB, btn)
    for s in cc_sets:
        t.set_slot(s, 3, f"Command_Construct{name}")

t.new_file(NEW_OBJECTS, "; Generals Reforged: new units (tools/content/). Loaded with the rest of Data\\INI\\Object.")
t.append(NEW_OBJECTS, "\n\n".join(objects))
t.save()
for hero, perk in PERKS.items():
    print(f"  {hero}: {perk}")

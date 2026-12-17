"""Content 03: one experimental weapon per faction, built from retail weapons, models and effects.

  USA   Laser Crusader      War Factory (button 12)    base, Superweapon
        The Laser General's laser tank (model AVLaserTnk, weapon Lazr_CrusaderTankGun) for the
        other USA sides, which never had it. Laser and Air Force generals: not added (Laser has it,
        Air Force has no tanks).
  China EMP Trooper         Barracks (button 5)        base, Tank, Infantry, Nuke
        Tank Hunter whose rockets do SUBDUAL_VEHICLE damage instead of normal damage: a hit fills a
        vehicle's subdual meter (the ECM Tank's and Microwave Tank's mechanic) and two hits disable a
        tank for a few seconds. Does nothing to infantry, aircraft or buildings.
  GLA   Toxin Rocket Buggy  Command Center (button 9/4/3) base, Toxin, Demolition, Stealth
        Rocket Buggy whose rockets leave a small toxin field where they land
        (ProjectileDetonationOCL, the Inferno Cannon's firewall mechanic, with the Toxin Shell field).
Run once: python tools/content/03_experimental_weapons.py
"""
import re

from lib import Tree, INI, clone_object, clone_block, inilib

t = Tree("experimental")
CB = f"{INI}/CommandButton.ini"
WEAP = f"{INI}/Weapon.ini"
NEW_OBJECTS = f"{INI}/Object/Reforged_Content.ini"
t.new_file(NEW_OBJECTS, "")
objects = []

# ------------------------------------------------------------------------------------ USA Laser Crusader
for pre, wf in (("", "AmericaWarFactoryCommandSet"), ("SupW_", "SupW_AmericaWarFactoryCommandSet")):
    name = f"Reforged_{pre}AmericaTankLaserCrusader"
    text, btn = clone_object(t, dict(
        clone="Lazr_AmericaTankCrusader", name=name, display="Laser Crusader",
        tokens={"Lazr_AmericaTankCrusaderCommandSet": f"{pre}AmericaTankCrusaderCommandSet",
                "Lazr_OCL_AmericanBattleDrone": "OCL_AmericanBattleDrone"},
        set=dict(BuildCost=1200, BuildTime=12, Side="America" if not pre else "AmericaSuperWeaponGeneral"),
        prerequisites=[f"Object = {pre}AmericaWarFactory", f"Object = {pre}AmericaStrategyCenter"],
        button=dict(type="UNIT_BUILD", label="&Laser Crusader",
                    tooltip="Experimental laser tank: instant-hit laser cannon, no shell travel time. \n \n Strong against: Vehicles \n Weak against: Infantry, Aircraft \n Requires: Strategy Center"),
    ))
    assert "Lazr_AmericaWarFactory" not in text and "Lazr_OCL" not in text, name
    objects.append(text)
    t.append(CB, btn)
    t.set_slot(wf, 12, f"Command_Construct{name}")

# ------------------------------------------------------------------------------------ China EMP Trooper
t.append(WEAP, clone_block(t, "Weapon", "ChinaInfantryTankHunterMissileLauncher", "Reforged_EMPTrooperMissileLauncher") .replace("\r\n", "\n"))
# Edit the clone in place (it was just appended): subdual damage that disables vehicles
for field, value in (("PrimaryDamage", "260.0"), ("PrimaryDamageRadius", "10.0"), ("DamageType", "SUBDUAL_VEHICLE"),
                     ("DelayBetweenShots", "2000"), ("AntiAirborneVehicle", "No"), ("AntiAirborneInfantry", "No")):
    t.set_field("Weapon", "Reforged_EMPTrooperMissileLauncher", field, value, rel=WEAP,
                why="EMP Trooper: subdual (disable) damage, 2 hits disable a tank")
for pre in ("", "Tank_", "Infa_", "Nuke_"):
    name = f"Reforged_{pre}ChinaInfantryEMPTrooper"
    text, btn = clone_object(t, dict(
        clone=f"{pre}ChinaInfantryTankHunter", name=name, display="EMP Trooper",
        set=dict(BuildCost=450, BuildTime=8),
        weapon_sets=[dict(conditions="None", weapons={"PRIMARY": "Reforged_EMPTrooperMissileLauncher"})],
        prerequisites=[f"Object = {pre}ChinaBarracks", f"Object = {pre}ChinaPropagandaCenter"],
        button=dict(type="UNIT_BUILD", label="E&MP Trooper",
                    tooltip="Experimental: EMP rockets disable enemy vehicles for a few seconds; two hits stop a tank. No damage. \n \n Strong against: Vehicles \n Weak against: Infantry, Aircraft \n Requires: Propaganda Center"),
    ))
    objects.append(text)
    t.append(CB, btn)
    t.set_slot(f"{pre}ChinaBarracksCommandSet", 5, f"Command_Construct{name}")

# ------------------------------------------------------------------------------------ GLA Toxin Rocket Buggy
TOXIN = {}
for w in ("BuggyRocketWeapon", "BuggyRocketWeaponUpgraded", "BuggyRocketREDWeapon"):
    new = "Reforged_Toxin" + w
    TOXIN[w] = new
    t.append(WEAP, clone_block(t, "Weapon", w, new).replace("\r\n", "\n"))
    t.insert_before_end("Weapon", new, f"  ProjectileDetonationOCL = OCL_PoisonFieldSmall {t.tag('each rocket leaves a toxin field')}", rel=WEAP)
GLA = [("", ["GLACommandCenterCommandSet"], 9), ("Chem_", ["Chem_GLACommandCenterCommandSet"], 4),
       ("Demo_", ["Demo_GLACommandCenterCommandSet", "Demo_GLACommandCenterCommandSetUpgrade"], 9),
       ("Slth_", ["Slth_GLACommandCenterCommandSet"], 3)]
for pre, cc_sets, slot in GLA:
    name = f"Reforged_{pre}GLAVehicleToxinRocketBuggy"
    text, btn = clone_object(t, dict(
        clone=f"{pre}GLAVehicleRocketBuggy", name=name, display="Toxin Rocket Buggy", tokens=TOXIN,
        set=dict(BuildCost=1200, BuildTime=12),
        prerequisites=[f"Object = {pre}GLAArmsDealer", f"Object = {pre}GLAPalace"],
        button=dict(type="UNIT_BUILD", label="To&xin Rocket Buggy",
                    tooltip="Experimental: rockets leave toxin fields where they land. \n \n Strong against: Infantry, Buildings \n Weak against: Tanks, Aircraft \n Requires: Palace"),
    ))
    objects.append(text)
    t.append(CB, btn)
    for s in cc_sets:
        t.set_slot(s, slot, f"Command_Construct{name}")

t.append(NEW_OBJECTS, "\n\n".join(objects))
t.save()

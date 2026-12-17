"""Soviet Union (WWII Red Army), playable side. Placeholder art: retail China models in Soviet red.

Every unit and building is a full clone of a retail China block (or, for the hero, GLA's Jarmen Kell)
with new names, prices and stats. The side uses China's general's promotion tree and powers (its
Command Center is a clone of China's, and the side has SCIENCE_CHINA), China's control bar art
(a cloned ControlBarScheme with Side = Soviet) and China's upgrades. Human players only: the skirmish
AI's scripts exist only for the retail sides, so an AI player given this side does nothing.
"""

SIDE = "Soviet"

# Retail China names inside cloned blocks -> Soviet names (prerequisites, command sets, spawned objects).
OBJECTS = {
    "ChinaCommandCenter": "Sov_CommandCenter", "ChinaPowerPlant": "Sov_PowerPlant",
    "ChinaBarracks": "Sov_Barracks", "ChinaSupplyCenter": "Sov_SupplyCenter",
    "ChinaWarFactory": "Sov_WarFactory", "ChinaAirfield": "Sov_Airfield",
    "ChinaPropagandaCenter": "Sov_PoliticalOffice", "ChinaBunker": "Sov_Bunker",
    "ChinaGattlingCannon": "Sov_FlakGun", "ChinaNuclearMissileLauncher": "Sov_MissileSilo",
    "ChinaVehicleDozer": "Sov_Dozer", "ChinaVehicleSupplyTruck": "Sov_SupplyTruck",
    "ChinaInfantryRedguard": "Sov_Conscript", "ChinaInfantryTankHunter": "Sov_AntiTankTeam",
    "ChinaTankBattleMaster": "Sov_T34", "ChinaTankOverlord": "Sov_IS2",
    "ChinaVehicleInfernoCannon": "Sov_Katyusha", "ChinaTankGattling": "Sov_FlakTank",
    "ChinaVehicleTroopCrawler": "Sov_TroopTruck", "ChinaTankDragon": "Sov_FlameTank",
    "ChinaJetMIG": "Sov_Yak",
}
BUILDING_SETS = ["CommandCenter", "PowerPlant", "Barracks", "SupplyCenter", "WarFactory", "Airfield",
                 "PropagandaCenter", "Bunker", "GattlingCannon", "NuclearMissile"]
TOKENS = dict(OBJECTS)
for b in BUILDING_SETS:  # building command sets, and the variant each switches to after the mines upgrade
    new = OBJECTS.get(f"China{b}", f"Sov_{b}").replace("Sov_", "")
    if b == "NuclearMissile":
        new = "MissileSilo"
    TOKENS[f"China{b}CommandSet"] = f"Sov_{new}CommandSet"
    TOKENS[f"China{b}CommandSetUpgrade"] = f"Sov_{new}CommandSetUpgrade"
TOKENS["ChinaDozerCommandSet"] = "Sov_DozerCommandSet"

# Retail command sets cloned with every construct button switched to the Soviet one (buttons that build
# a China object the Soviets don't have are dropped). Slot overrides: None removes the slot.
CLONE_SETS = {src: dst for src, dst in TOKENS.items() if src.endswith(("CommandSet", "CommandSetUpgrade"))}
SET_OVERRIDES = {
    # China's Command Center sets also hold the Overlord Fortress (super unit), which needs China buildings.
    "Sov_CommandCenterCommandSet": {11: None},
    "Sov_CommandCenterCommandSetUpgrade": {11: None},
}

FACTION = dict(
    display="Soviet Union",
    template_clone="FactionChina",
    base_side="China",
    color="R:200 G:16 B:16",
    command_center="Sov_CommandCenter",
    dozer="Sov_Dozer",
    intrinsic_sciences=["SCIENCE_CHINA"],  # China's promotion tree and general's powers
    # Use China's promotion screens and power bar instead of empty Soviet ones.
    science_sets={1: "SCIENCE_CHINA_CommandSetRank1", 3: "SCIENCE_CHINA_CommandSetRank3",
                  8: "SCIENCE_CHINA_CommandSetRank8"},
    shortcut_set_name="SpecialPowerShortcutChina",
    control_bar_scheme="China8x6",
)

T = "\\n \\n "  # tooltip paragraph break, as retail strings write it


def unit(name, clone, display, label, tooltip, cost=None, time=None, health=None, **extra):
    spec = dict(name=name, clone=clone, display=display,
                button=dict(type="UNIT_BUILD", label=label, tooltip=tooltip.replace("|", T)))
    fields = dict(extra.pop("set", {}))
    if cost is not None:
        fields["BuildCost"] = cost
    if time is not None:
        fields["BuildTime"] = time
    if fields:
        spec["set"] = fields
    if health is not None:
        spec["body"] = dict(MaxHealth=f"{health:.1f}", InitialHealth=f"{health:.1f}")
    spec.update(extra)
    return spec


def building(name, clone, display, label, tooltip, **extra):
    spec = unit(name, clone, display, label, tooltip, **extra)
    spec["button"]["type"] = "DOZER_CONSTRUCT"
    return spec  # its CommandSet lines are switched to the Soviet sets by TOKENS


BLOCKS = [
    # ---------------------------------------------------------------- buildings
    building("Sov_CommandCenter", "ChinaCommandCenter", "Soviet Headquarters", "&Headquarters",
             "Command center. Builds Construction Trucks and calls in general's powers."),
    building("Sov_PowerPlant", "ChinaPowerPlant", "Power Station", "&Power Station",
             "Provides power to the base. Can be overcharged."),
    building("Sov_Barracks", "ChinaBarracks", "Barracks", "&Barracks", "Trains Red Army infantry."),
    building("Sov_SupplyCenter", "ChinaSupplyCenter", "Supply Depot", "&Supply Depot",
             "Receives supplies. Builds Supply Trucks."),
    building("Sov_WarFactory", "ChinaWarFactory", "Tank Factory", "&Tank Factory", "Builds Soviet armor."),
    building("Sov_Airfield", "ChinaAirfield", "Airfield", "&Airfield", "Builds and rearms Yak fighters."),
    building("Sov_PoliticalOffice", "ChinaPropagandaCenter", "Political Office", "Po&litical Office",
             "Researches Nationalism and Subliminal Messaging. Unlocks the IS-2 and Katyusha."),
    building("Sov_Bunker", "ChinaBunker", "Bunker", "B&unker", "Infantry fire from inside."),
    building("Sov_FlakGun", "ChinaGattlingCannon", "Flak Gun", "&Flak Gun",
             "Base defense against infantry and aircraft."),
    building("Sov_MissileSilo", "ChinaNuclearMissileLauncher", "Missile Silo", "&Missile Silo",
             "Superweapon. Launches a nuclear missile. Researches nuclear tank upgrades."),
    # ---------------------------------------------------------------- units
    unit("Sov_Dozer", "ChinaVehicleDozer", "Construction Truck", "&Construction Truck",
         "Builds and repairs structures."),
    unit("Sov_SupplyTruck", "ChinaVehicleSupplyTruck", "Supply Truck", "Supply &Truck", "Gathers supplies."),
    unit("Sov_Conscript", "ChinaInfantryRedguard", "Conscript", "&Conscript",
         "Cheap rifle infantry, trained in pairs. Strength in numbers.|Strong against: Infantry", cost=250),
    unit("Sov_AntiTankTeam", "ChinaInfantryTankHunter", "Anti-Tank Team", "&Anti-Tank Team",
         "Infantry with anti-tank rockets.|Strong against: Vehicles"),
    unit("Sov_T34", "ChinaTankBattleMaster", "T-34/85", "T-&34/85",
         "Reliable medium tank. Cheaper and faster to build than other main tanks.|Strong against: Vehicles",
         cost=700, time=9),
    unit("Sov_IS2", "ChinaTankOverlord", "IS-2 Heavy Tank", "&IS-2 Heavy Tank",
         "Heavy breakthrough tank; can carry a Gattling Cannon, Propaganda Tower or Battle Bunker.|Strong against: Vehicles, Structures",
         cost=1800, health=1150),
    unit("Sov_Katyusha", "ChinaVehicleInfernoCannon", "Katyusha", "&Katyusha",
         "Rocket artillery: long range fire on ground targets.|Strong against: Infantry, Structures"),
    unit("Sov_FlakTank", "ChinaTankGattling", "Flak Tank", "F&lak Tank",
         "Rapid-fire cannon that hits ground and air.|Strong against: Infantry, Aircraft"),
    unit("Sov_TroopTruck", "ChinaVehicleTroopCrawler", "Troop Truck", "T&roop Truck",
         "Transport that comes with a squad of Conscripts."),
    unit("Sov_FlameTank", "ChinaTankDragon", "Flame Tank", "Fla&me Tank",
         "Flamethrower tank; clears garrisons.|Strong against: Infantry, Structures"),
    unit("Sov_Yak", "ChinaJetMIG", "Yak Fighter", "&Yak Fighter", "Fighter-bomber with rockets.|Strong against: Vehicles, Aircraft"),
    # ---------------------------------------------------------------- hero (China's Barracks builds Black Lotus; this replaces her)
    unit("Sov_Sniper", "GLAInfantryJarmenKell", "Red Army Sniper", "Red Army &Sniper",
         "Hero, one at a time. Long-range rifle; can shoot the crew out of a vehicle. Starts at Veteran.|Strong against: Infantry, Vehicles",
         prerequisites=["Object = Sov_Barracks", "Object = Sov_PoliticalOffice"],
         add="  Behavior = VeterancyGainCreate ModuleTag_RF_Veteran\r\n    StartingLevel = VETERAN\r\n  End"),
]

# The China Barracks set builds Black Lotus in slot 4; the Soviet clone builds the Sniper there instead.
SET_OVERRIDES["Sov_BarracksCommandSet"] = {4: "Command_ConstructSov_Sniper"}
SET_OVERRIDES["Sov_BarracksCommandSetUpgrade"] = {4: "Command_ConstructSov_Sniper"}

STRINGS = {}

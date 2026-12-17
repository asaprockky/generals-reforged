"""Content 01: three new general's powers (USA Humvee Drop, China Napalm Strike, GLA Tunnel Ambush).

Each is a Rank 3 power for 1 general's point, given to the base faction and its three generals
(not the Boss general). Data only, retail module types and special power enums:
  - Humvee Drop uses enum SPECIAL_TANK_PARADROP, which only the China Tank General uses, so no USA
    object has two powers of one type (the shortcut bar and AI look powers up by type).
  - Napalm Strike already sits on every China command center in retail (module, MiG strike OCL,
    command button), but its science is "not purchasable". It is made purchasable here.
  - Tunnel Ambush uses enum SPECIAL_TERROR_CELL, unused by any retail command center.
Run once: python tools/content/01_generals_powers.py
"""
from lib import Tree, INI

t = Tree("powers")
CS = f"{INI}/CommandSet.ini"
CB = f"{INI}/CommandButton.ini"
SCI = f"{INI}/Science.ini"
SP = f"{INI}/SpecialPower.ini"
OCL = f"{INI}/ObjectCreationList.ini"
PT = f"{INI}/PlayerTemplate.ini"
NL = "\n"

# -------------------------------------------------------------------------------- USA Humvee Drop
# (command center, its command sets, rank 3 set, shortcut set or None, humvee, cargo plane, prefix)
USA = [
    ("AmericaCommandCenter", ["AmericaCommandCenterCommandSet"], "SCIENCE_AMERICA_CommandSetRank3",
     "SpecialPowerShortcutUSA", "AmericaVehicleHumvee", "AmericaJetCargoPlane", ""),
    ("SupW_AmericaCommandCenter", ["SupW_AmericaCommandCenterCommandSet"], "SupW_SCIENCE_AMERICA_CommandSetRank3",
     "SupW_SpecialPowerShortcutUSA", "SupW_AmericaVehicleHumvee", "SupW_AmericaJetCargoPlane", "SupW_"),
    ("Lazr_AmericaCommandCenter", ["Lazr_AmericaCommandCenterCommandSet"], "Lazr_SCIENCE_AMERICA_CommandSetRank3",
     None, "Lazr_AmericaVehicleHumvee", "Lazr_AmericaJetCargoPlane", "Lazr_"),
    ("AirF_AmericaCommandCenter", ["AirF_AmericaCommandCenterCommandSet"], "AirF_SCIENCE_AMERICA_CommandSetRank3",
     None, "AirF_AmericaVehicleHumvee", "AirF_AmericaJetCargoPlane", "AirF_"),
]

t.append(SCI, """
Science Reforged_SCIENCE_HumveeDrop
  PrerequisiteSciences = SCIENCE_AMERICA SCIENCE_Rank3
  SciencePurchasePointCost = 1
  IsGrantable = Yes
  DisplayName = SCIENCE:ReforgedHumveeDrop
  Description = CONTROLBAR:ToolTipReforgedScienceHumveeDrop
End
""")
t.append(SP, """
SpecialPower Reforged_SuperweaponHumveeDrop
  Enum                = SPECIAL_TANK_PARADROP ; only the China Tank General uses this type in retail
  ReloadTime          = 300000   ; in milliseconds
  RequiredScience     = Reforged_SCIENCE_HumveeDrop
  PublicTimer         = No
  SharedSyncedTimer   = Yes
  RadiusCursorRadius  = 50
  ShortcutPower       = Yes
  AcademyClassify     = ACT_SUPERPOWER
End
""")
for cc, sets, rank3, shortcut, humvee, plane, pre in USA:
    ocl = f"Reforged_{pre}SUPERWEAPON_HumveeDrop"
    t.append(OCL, f"""
ObjectCreationList {ocl}
  DeliverPayload
    Transport = {plane}
    StartAtPreferredHeight = Yes
    StartAtMaxSpeed = Yes
    MaxAttempts = 4
    DropOffset = X:0 Y:0 Z:-10
    DropDelay = 150
    ParachuteDirectly = No
    PutInContainer = LargeParachute
    Payload = {humvee} 2
    DeliveryDistance = 0
    PreOpenDistance = 300
    DeliveryDecalRadius = 50
    DeliveryDecal
      Texture           = SCCParadrop_USA
      Style             = SHADOW_ALPHA_DECAL
      OpacityMin        = 25%
      OpacityMax        = 50%
      OpacityThrobTime  = 500
      Color             = R:227 G:229 B:22 A:255
      OnlyVisibleToOwningPlayer = Yes
    End
  End
End
""")
    t.insert_before_end("Object", cc, f"""
  Behavior           = OCLSpecialPower ModuleTag_RF_HumveeDrop {t.tag('Humvee Drop general power')}
    SpecialPowerTemplate = Reforged_SuperweaponHumveeDrop
    OCL                  = {ocl}
    CreateLocation       = CREATE_AT_EDGE_NEAR_SOURCE
    OCLAdjustPositionToPassable = Yes
  End
""")
    for s in sets:
        t.set_slot(s, 3, "Reforged_Command_HumveeDrop")
    t.set_slot(rank3, 2, "Reforged_Command_PurchaseScienceHumveeDrop")
    if shortcut:
        t.set_slot(shortcut, 11, "Reforged_Command_HumveeDropFromShortcut")

t.append(CB, """
CommandButton Reforged_Command_HumveeDrop
  Command             = SPECIAL_POWER
  SpecialPower        = Reforged_SuperweaponHumveeDrop
  Options             = NEED_SPECIAL_POWER_SCIENCE NEED_TARGET_POS CONTEXTMODE_COMMAND
  TextLabel           = CONTROLBAR:ReforgedHumveeDrop
  ButtonImage         = SAHummer
  ButtonBorderType    = ACTION
  DescriptLabel       = CONTROLBAR:TooltipReforgedHumveeDrop
  RadiusCursorType    = PARADROP
  InvalidCursorName   = GenericInvalid
End

CommandButton Reforged_Command_HumveeDropFromShortcut
  Command             = SPECIAL_POWER_FROM_SHORTCUT
  SpecialPower        = Reforged_SuperweaponHumveeDrop
  Options             = NEED_SPECIAL_POWER_SCIENCE NEED_TARGET_POS CONTEXTMODE_COMMAND
  TextLabel           = GUI:Reforged_SuperweaponHumveeDrop
  ButtonImage         = SAHummer
  DescriptLabel       = CONTROLBAR:TooltipReforgedHumveeDrop
  RadiusCursorType    = PARADROP
  InvalidCursorName   = GenericInvalid
End

CommandButton Reforged_Command_PurchaseScienceHumveeDrop
  Command           = PURCHASE_SCIENCE
  Science           = Reforged_SCIENCE_HumveeDrop
  ButtonImage       = SAHummer
  ButtonBorderType  = UPGRADE
End
""")
# The USA bar shows 10 shortcut buttons; the Superweapon General's 11 (same window). Show 11.
t.set_field("PlayerTemplate", "FactionAmerica", "SpecialPowerShortcutButtonCount", "11", expect="10",
            why="was 10; 11th button for Humvee Drop, the same window shows 11 for the Superweapon General")
t.string("SCIENCE:ReforgedHumveeDrop", "Humvee Drop")
t.string("CONTROLBAR:ToolTipReforgedScienceHumveeDrop",
         "Drop two Humvees from a cargo plane anywhere you can see \n \n Deploy from: Command Center")
t.string("CONTROLBAR:ReforgedHumveeDrop", "&Humvee Drop")
t.string("CONTROLBAR:TooltipReforgedHumveeDrop", "Drops two Humvees by parachute \n \n Countdown Timer: 5:00")
t.string("GUI:Reforged_SuperweaponHumveeDrop", "Humvee Drop")

# -------------------------------------------------------------------------------- China Napalm Strike
CHINA = [
    # command center, command sets (normal + mines upgrade), slot for the button or None (already there), rank 3, shortcut
    ("ChinaCommandCenter", ["ChinaCommandCenterCommandSet", "ChinaCommandCenterCommandSetUpgrade"], None,
     "SCIENCE_CHINA_CommandSetRank3", "SpecialPowerShortcutChina"),
    ("Tank_ChinaCommandCenter", ["Tank_ChinaCommandCenterCommandSet", "Tank_ChinaCommandCenterCommandSetUpgrade"], 11,
     "Tank_SCIENCE_CHINA_CommandSetRank3", "Tank_SpecialPowerShortcutChina"),
    ("Infa_ChinaCommandCenter", ["Infa_ChinaCommandCenterCommandSet", "Infa_ChinaCommandCenterCommandSetUpgrade"], 11,
     "Infa_SCIENCE_CHINA_CommandSetRank3", "Infa_SpecialPowerShortcutChina"),
    ("Nuke_ChinaCommandCenter", ["Nuke_ChinaCommandCenterCommandSet", "Nuke_ChinaCommandCenterCommandSetUpgrade"], None,
     "Nuke_SCIENCE_CHINA_CommandSetRank3", "Nuke_SpecialPowerShortcutChina"),
]
t.set_field("Science", "SCIENCE_NapalmStrike", "PrerequisiteSciences", "SCIENCE_CHINA SCIENCE_Rank3", expect="None")
t.set_field("Science", "SCIENCE_NapalmStrike", "SciencePurchasePointCost", "1", expect="0",
            why="was 0 (not purchasable): retail left the power unused")
t.set_field("Science", "SCIENCE_NapalmStrike", "DisplayName", "SCIENCE:ReforgedNapalmStrike", expect="SCIENCE:TempName")
t.set_field("Science", "SCIENCE_NapalmStrike", "Description", "CONTROLBAR:ToolTipReforgedScienceNapalmStrike",
            expect="SCIENCE:TempDescription")
t.set_field("SpecialPower", "SuperweaponNapalmStrike", "ReloadTime", "360000", expect="600000",
            why="was 600000; 6 minutes for a Rank 3 power")
for b in ("Command_NapalmStrike", "Command_NapalmStrikeFromShortcut"):
    t.set_field("CommandButton", b, "DescriptLabel", "CONTROLBAR:TooltipReforgedNapalmStrike",
                expect="CONTROLBAR:TempDescription")
for cc, sets, slot, rank3, shortcut in CHINA:
    for s in sets:
        if slot is None:
            assert t.slots(s)[3] == "Command_NapalmStrike", s
        else:
            t.set_slot(s, slot, "Command_NapalmStrike")
    t.set_slot(rank3, 2, "Reforged_Command_PurchaseScienceNapalmStrike")
    free = [n for n in range(1, 11) if n not in t.slots(shortcut)]
    t.set_slot(shortcut, free[0], "Command_NapalmStrikeFromShortcut")
    assert "SuperweaponNapalmStrike" in t.block_text(t.file_of("Object", cc), "Object", cc), cc
t.append(CB, """
CommandButton Reforged_Command_PurchaseScienceNapalmStrike
  Command           = PURCHASE_SCIENCE
  Science           = SCIENCE_NapalmStrike
  ButtonImage       = SNFirestorm
  ButtonBorderType  = UPGRADE
End
""")
t.string("SCIENCE:ReforgedNapalmStrike", "Napalm Strike")
t.string("CONTROLBAR:ToolTipReforgedScienceNapalmStrike",
         "Five MiGs fire napalm missiles at the target \n \n Deploy from: Command Center")
t.string("CONTROLBAR:TooltipReforgedNapalmStrike", "Calls in five MiGs with napalm missiles \n \n Countdown Timer: 6:00")

# -------------------------------------------------------------------------------- GLA Tunnel Ambush
GLA = [
    ("GLACommandCenter", ["GLACommandCenterCommandSet"], "SCIENCE_GLA_CommandSetRank3", "SpecialPowerShortcutGLA", ""),
    ("Chem_GLACommandCenter", ["Chem_GLACommandCenterCommandSet"], "Chem_SCIENCE_GLA_CommandSetRank3",
     "Chem_SpecialPowerShortcutGLA", "Chem_"),
    ("Demo_GLACommandCenter", ["Demo_GLACommandCenterCommandSet", "Demo_GLACommandCenterCommandSetUpgrade"],
     "Demo_SCIENCE_GLA_CommandSetRank3", "Demo_SpecialPowerShortcutGLA", "Demo_"),
    ("Slth_GLACommandCenter", ["Slth_GLACommandCenterCommandSet"], "Slth_SCIENCE_GLA_CommandSetRank3",
     "Slth_SpecialPowerShortcutGLA", "Slth_"),
]
t.append(SCI, """
Science Reforged_SCIENCE_TunnelAmbush
  PrerequisiteSciences = SCIENCE_GLA SCIENCE_Rank3
  SciencePurchasePointCost = 1
  IsGrantable = Yes
  DisplayName = SCIENCE:ReforgedTunnelAmbush
  Description = CONTROLBAR:ToolTipReforgedScienceTunnelAmbush
End
""")
t.append(SP, """
SpecialPower Reforged_SuperweaponTunnelAmbush
  Enum                    = SPECIAL_TERROR_CELL ; unused by any retail command center
  ReloadTime              = 300000   ; in milliseconds
  RequiredScience         = Reforged_SCIENCE_TunnelAmbush
  PublicTimer             = No
  InitiateAtLocationSound = RebelAmbushActivated
  SharedSyncedTimer       = Yes
  RadiusCursorRadius      = 50
  ShortcutPower           = Yes
  AcademyClassify         = ACT_SUPERPOWER
End
""")
for cc, sets, rank3, shortcut, pre in GLA:
    ocl = f"Reforged_{pre}SUPERWEAPON_TunnelAmbush"
    t.append(OCL, f"""
ObjectCreationList {ocl}
  CreateObject
    ObjectNames = {pre}GLAInfantryTunnelDefender
    Count = 4
    SpreadFormation = Yes
    MinDistanceAFormation = 20.0
    MinDistanceBFormation = 30.0
    MaxDistanceFormation = 400.0
    FadeIn = Yes
    FadeTime = 2000
    DiesOnBadLand = Yes
  End
  CreateObject
    ObjectNames = {pre}GLAInfantryRebel
    Count = 2
    SpreadFormation = Yes
    MinDistanceAFormation = 20.0
    MinDistanceBFormation = 30.0
    MaxDistanceFormation = 400.0
    FadeIn = Yes
    FadeTime = 2000
    DiesOnBadLand = Yes
  End
End
""")
    t.insert_before_end("Object", cc, f"""
  Behavior           = OCLSpecialPower ModuleTag_RF_TunnelAmbush {t.tag('Tunnel Ambush general power')}
    SpecialPowerTemplate = Reforged_SuperweaponTunnelAmbush
    OCL                  = {ocl}
    CreateLocation       = CREATE_AT_LOCATION
    OCLAdjustPositionToPassable = Yes
  End
""")
    for s in sets:
        t.set_slot(s, 2, "Reforged_Command_TunnelAmbush")
    t.set_slot(rank3, 2, "Reforged_Command_PurchaseScienceTunnelAmbush")
    free = [n for n in range(1, 11) if n not in t.slots(shortcut)]
    t.set_slot(shortcut, free[0], "Reforged_Command_TunnelAmbushFromShortcut")
t.append(CB, """
CommandButton Reforged_Command_TunnelAmbush
  Command           = SPECIAL_POWER
  SpecialPower      = Reforged_SuperweaponTunnelAmbush
  Options           = NEED_SPECIAL_POWER_SCIENCE NEED_TARGET_POS CONTEXTMODE_COMMAND
  TextLabel         = CONTROLBAR:ReforgedTunnelAmbush
  ButtonImage       = SURPG
  ButtonBorderType  = ACTION
  DescriptLabel     = CONTROLBAR:TooltipReforgedTunnelAmbush
  RadiusCursorType  = AMBUSH
  InvalidCursorName = GenericInvalid
End

CommandButton Reforged_Command_TunnelAmbushFromShortcut
  Command           = SPECIAL_POWER_FROM_SHORTCUT
  SpecialPower      = Reforged_SuperweaponTunnelAmbush
  Options           = NEED_SPECIAL_POWER_SCIENCE NEED_TARGET_POS CONTEXTMODE_COMMAND
  TextLabel         = GUI:Reforged_SuperweaponTunnelAmbush
  ButtonImage       = SURPG
  DescriptLabel     = CONTROLBAR:TooltipReforgedTunnelAmbush
  RadiusCursorType  = AMBUSH
  InvalidCursorName = GenericInvalid
End

CommandButton Reforged_Command_PurchaseScienceTunnelAmbush
  Command           = PURCHASE_SCIENCE
  Science           = Reforged_SCIENCE_TunnelAmbush
  ButtonImage       = SURPG
  ButtonBorderType  = UPGRADE
End
""")
t.string("SCIENCE:ReforgedTunnelAmbush", "Tunnel Ambush")
t.string("CONTROLBAR:ToolTipReforgedScienceTunnelAmbush",
         "A squad of 4 RPG Troopers and 2 Rebels climbs out of hidden tunnels anywhere \n \n Deploy from: Command Center")
t.string("CONTROLBAR:ReforgedTunnelAmbush", "&Tunnel Ambush")
t.string("CONTROLBAR:TooltipReforgedTunnelAmbush", "Creates 4 RPG Troopers and 2 Rebels \n \n Countdown Timer: 5:00")
t.string("GUI:Reforged_SuperweaponTunnelAmbush", "Tunnel Ambush")

t.save()

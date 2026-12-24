"""Content 04: game modes, as far as game data allows.

New maps or map variants (superweapons only, 10-minute no rush, infantry only) need map files with
scripts, made in WorldBuilder; they cannot be written or checked here (see docs/content-additions.md).
What data can do: more starting money choices in the Skirmish and LAN setup screens. The list comes from
MultiplayerStartingMoneyChoice blocks in Data\\INI\\Multiplayer.ini (EA source: INIMultiplayer.cpp,
GUIUtil.cpp PopulateStartingCashComboBox), shown in the order they are defined.
Run once: python tools/content/04_game_modes.py
"""
from lib import Tree, INI

t = Tree("game-modes")
MP = f"{INI}/multiplayer.ini"  # retail file name is lower case
lines = t.lines(MP)
text = "\n".join(lines)
assert text.count("MultiplayerStartingMoneyChoice") == 4, "expected the 4 retail choices"
# Insert a low-money choice before the retail 5000 one, and two rich choices after 50000.
i = next(n for n, l in enumerate(lines) if l.strip() == "Value = 5000")
start = max(n for n in range(i) if lines[n].strip() == "MultiplayerStartingMoneyChoice")
lines[start:start] = ["MultiplayerStartingMoneyChoice " + t.tag("low money game"), "  Value = 2000", "End", ""]
j = next(n for n, l in enumerate(lines) if l.strip() == "Value = 50000")
end = next(n for n in range(j, len(lines)) if lines[n].strip() == "End")
lines[end + 1:end + 1] = ["", "MultiplayerStartingMoneyChoice " + t.tag("rich game"), "  Value = 100000", "End",
                          "", "MultiplayerStartingMoneyChoice " + t.tag("money is no object"), "  Value = 1000000", "End"]
t.save()

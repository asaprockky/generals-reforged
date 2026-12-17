"""Check that every field and module in mod/ INI files is one the retail Zero Hour 1.04 parser knows.

The retail exe stops at startup on an unknown field, an unknown module class or an unknown nested
block. This compares the mod's INI blocks with the retail data in baseline/zh (the files that ship
with Zero Hour 1.04, parsed by the same exe): every (block context, field) pair in mod/ must also
appear somewhere in retail data. A context is the top-level block type plus the chain of nested
blocks, with module classes spelled out, e.g. Object > Behavior=OCLSpecialPower.
Retail data does not use every field the parser knows, so a miss is not always an error; it is listed
so it can be checked against EA's source (electronicarts/CnC_Generals_Zero_Hour) by hand, and known
good pairs can be added to ALLOW below with the source file that defines them.

It also reports lines that sit outside any top-level block (a sign of a missing or extra End).

Usage: python tools/check-retail-fields.py [--all]   (default: only files that differ from retail)
"""
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "factiongen"))
import inilib  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ROOT, "baseline", "zh", "Data", "INI")
MOD = os.path.join(ROOT, "mod", "Data", "INI")

# Pairs the retail parser accepts that retail data never uses: (context, field, where in EA source).
ALLOW = {
    ("Object > Behavior=StealthUpdate", "GrantedBySpecialPower"): "GameLogic/Object/Update/StealthUpdate.cpp",
    ("Object > Behavior=FireWeaponWhenDeadBehavior", "ExemptStatus"): "GameLogic/Object/Die/DieModule.cpp (DieMuxData)",
    ("PlayerTemplate", "StartingUnit1"): "Common/RTS/PlayerTemplate.cpp (StartingUnit0..9)",
}

# Lines in blocks this checker does not open (StaticGameLOD = High ...): (file, key, where in EA source).
STRAY_ALLOW = {
    ("gamelod.ini", "UseHeatEffects"): "Common/GameLOD.cpp (StaticGameLODInfo)",
}

SKIP_FILES = {"mappedimages"}  # MappedImage files: plain coordinates, not checked


def walk_contexts(text, path, out, strays):
    """Add (context, field) for every line of the top-level blocks in text."""
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        code = inilib.code_part(lines[i])
        parts = code.split()
        if parts and parts[0] in inilib.TOP_TYPES and len(parts) >= 2 and "=" not in code:
            stack = [parts[0]]
            j = i + 1
            while j < len(lines):
                c = inilib.code_part(lines[j])
                if not c:
                    j += 1
                    continue
                if c.lower() == "end" or c.startswith("End "):
                    stack.pop()
                    if not stack:
                        break
                    j += 1
                    continue
                ctx = " > ".join(stack)
                if "=" in c:
                    key, val = c.split("=", 1)
                    key = key.strip()
                    out.add((ctx, key))
                    if key in inilib.NESTED_KEYS:
                        cls = val.split()[0] if key in ("Behavior", "Draw", "Body", "ClientUpdate", "ClientBehavior") and val.split() else ""
                        stack.append(f"{key}={cls}" if cls else key)
                else:
                    word = c.split()[0]
                    out.add((ctx, word))
                    if inilib.is_nested_open(c):  # also "ConditionState X" without '=' (retail typo the game accepts)
                        stack.append(word)
                j += 1
            i = j + 1
        else:
            if code:
                strays.append((path, i + 1, code))
            i += 1


def collect(top, rel_filter=None):
    pairs, strays, per_file = set(), [], {}
    for dirpath, _dirs, names in os.walk(top):
        if any(s in dirpath.lower() for s in SKIP_FILES):
            continue
        for n in names:
            if not n.lower().endswith(".ini"):
                continue
            full = os.path.join(dirpath, n)
            rel = os.path.relpath(full, top)
            if rel_filter and not rel_filter(rel, full):
                continue
            with open(full, encoding="latin-1") as f:
                text = f.read()
            got = set()
            walk_contexts(text, rel, got, strays)
            per_file[rel] = got
            pairs |= got
    return pairs, strays, per_file


def main(argv):
    check_all = "--all" in argv
    known, base_strays, _ = collect(BASE)
    if base_strays:
        print(f"note: {len(base_strays)} stray line(s) in retail data (parser limits), e.g. {base_strays[0]}")

    def differs(rel, full):
        if check_all:
            return True
        b = os.path.join(BASE, rel)
        if not os.path.exists(b):
            return True
        with open(b, "rb") as f1, open(full, "rb") as f2:
            return f1.read() != f2.read()

    _, strays, per_file = collect(MOD, differs)
    problems = 0
    for rel, pairs in sorted(per_file.items()):
        for ctx, field in sorted(pairs - known):
            if (ctx, field) in ALLOW:
                continue
            problems += 1
            print(f"{rel}: [{ctx}] field '{field}' is not used anywhere in retail data")
    def stray_key(path, code):
        return path.lower(), re.split(r"[\s=]", code, maxsplit=1)[0]
    base_stray_keys = {stray_key(p, c) for p, _l, c in base_strays}
    for path, line, code in strays:
        if stray_key(path, code) in base_stray_keys or stray_key(path, code) in {(f, k) for f, k in STRAY_ALLOW}:
            continue
        problems += 1
        print(f"{path}:{line}: line outside any block: {code}")
    print(f"\n{len(per_file)} file(s) checked, {problems} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

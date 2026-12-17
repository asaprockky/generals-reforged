"""Startup-crash checks the other two checkers don't cover, over the effective data (baseline/zh + mod/).

- a top-level block name defined twice in the same kind (the retail exe reports duplicate objects,
  weapons, buttons ... at startup), new names only (retail itself has a few)
- a module tag used twice inside one Object (EA: "duplicate module tag" assertion, the second module is lost)
- CommandSet slots outside 1..18 (MAX_COMMANDS_PER_SET; only 1..14 are shown)
- TextLabel / DescriptLabel / DisplayName labels on changed lines that are missing from generals.csf
  (labels retail already uses without a string are not reported)
- more than 128 upgrades (UPGRADE_MAX_COUNT)

Usage: python tools/check-blocks.py
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "factiongen"))
sys.path.insert(0, HERE)
import csftool  # noqa: E402
import inilib  # noqa: E402

ROOT = os.path.dirname(HERE)


def base_files():
    out = {}
    for dirpath, _dirs, names in os.walk(inilib.BASE):
        for n in names:
            if n.lower().endswith(".ini"):
                full = os.path.join(dirpath, n)
                out[os.path.relpath(full, inilib.BASE).lower()] = full
    return out


def main():
    files = inilib.effective_ini_files()
    bases = base_files()
    base_count = {}
    for rel, full in bases.items():
        with open(full, encoding="latin-1") as f:
            for btype, name, _s, _e in inilib.parse_blocks(f.read()):
                key = (btype, name.lower())
                base_count[key] = base_count.get(key, 0) + (0 if rel.startswith("maps") else 1)
    seen, problems = {}, 0
    for rel, full in files.items():
        with open(full, encoding="latin-1") as f:
            text = f.read()
        lines = text.splitlines()
        in_mod = full.startswith(inilib.MOD)
        for btype, name, s, e in inilib.parse_blocks(text):
            if btype in ("MappedImage", "AudioEvent"):
                continue
            key = (btype, name.lower())
            seen.setdefault(key, []).append(rel)
            if btype == "Object":
                tags = re.findall(r"^\s*(?:Behavior|Draw|Body|ClientUpdate|ClientBehavior)\s*=\s*\w+\s+(\w+)",
                                  "\n".join(lines[s:e + 1]), re.M)
                dup = {t for t in tags if tags.count(t) > 1}
                if dup and in_mod:
                    print(f"{rel}: Object {name}: module tag(s) used twice: {', '.join(sorted(dup))}")
                    problems += 1
            if btype == "CommandSet":
                for m in re.finditer(r"^\s*(\d+)\s*=", "\n".join(lines[s:e + 1]), re.M):
                    if not 1 <= int(m.group(1)) <= 18:
                        print(f"{rel}: CommandSet {name}: slot {m.group(1)} out of range")
                        problems += 1
    for key, rels in seen.items():
        rels = [r for r in rels if not r.startswith("maps")]  # map.ini overrides a block for one map on purpose
        if len(rels) > 1 and len(rels) > base_count.get(key, 0):
            print(f"{key[0]} {key[1]} defined {len(rels)} times: {', '.join(rels)}")
            problems += 1
    upgrades = sum(1 for k in seen if k[0] == "Upgrade")
    if upgrades > 128:
        print(f"{upgrades} upgrades, more than UPGRADE_MAX_COUNT 128")
        problems += 1
    # labels on mod lines that differ from baseline
    csf = csftool.CsfFile.load(os.path.join(ROOT, "mod", "Data", "English", "generals.csf"))
    labels = {(l.name.decode("ascii") if isinstance(l.name, bytes) else l.name).lower() for l in csf.labels}
    for rel, full in files.items():
        if not full.startswith(inilib.MOD):
            continue
        base_path = bases.get(rel, "")
        base_lines, base_text = set(), ""
        if base_path:
            with open(base_path, encoding="latin-1") as f:
                base_text = f.read()
                base_lines = {l.strip() for l in base_text.splitlines()}
        with open(full, encoding="latin-1") as f:
            for n, line in enumerate(f, 1):
                if line.strip() in base_lines:
                    continue
                m = re.match(r"^\s*(?:TextLabel|DescriptLabel|DisplayName|Description)\s*=\s*([\w:]+)", inilib.code_part(line))
                if m and ":" in m.group(1) and m.group(1).lower() not in labels and m.group(1) not in base_text:
                    print(f"{rel}:{n}: label {m.group(1)} is not in generals.csf")
                    problems += 1
    print(f"\n{upgrades} upgrades; {problems} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())

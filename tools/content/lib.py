"""Small editing helpers for the Reforged content scripts (tools/content/NN_*.py).

The retail Zero Hour 1.04 exe reads only Data\\INI\\<Kind>.ini for every kind except Object, whose
folder Data\\INI\\Object\\ is read whole. So new blocks go INTO the main files (Weapon.ini,
CommandSet.ini, ...), in a marked section at the end, never into Kind\\*.ini subfolders. A file the
mod does not have yet is copied from baseline/zh first (the .big's copy replaces retail's whole file).

Every edit asserts what it expects to find, so a script run on the wrong tree stops instead of
writing a half change. Each script is run once, on top of the previous one's commit.
"""
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools", "factiongen"))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import inilib  # noqa: E402
import csftool  # noqa: E402

MOD = os.path.join(ROOT, "mod")
BASE = os.path.join(ROOT, "baseline", "zh")
INI = "Data/INI"
CSF = os.path.join(MOD, "Data", "English", "generals.csf")


class EditError(Exception):
    pass


class Tree:
    """Buffered view of mod/ INI files; save() writes them back (LF like the rest of mod/, latin-1)."""

    def __init__(self, feature):
        self.feature = feature
        self.files = {}  # rel -> list of lines (no line endings)
        self.strings = {}
        self.idx = inilib.Index()

    # ---------------------------------------------------------------- files
    def lines(self, rel):
        if rel not in self.files:
            path = os.path.join(MOD, rel)
            if not os.path.exists(path):
                base = os.path.join(BASE, rel)
                if not os.path.exists(base):
                    raise EditError(f"{rel}: not in mod/ or baseline/")
                os.makedirs(os.path.dirname(path), exist_ok=True)
                shutil.copyfile(base, path)
                print(f"copied retail {rel} into mod/")
            with open(path, encoding="latin-1", newline="") as f:
                self.files[rel] = f.read().splitlines()
        return self.files[rel]

    def new_file(self, rel, header):
        """Start a new mod file (or reuse it if an earlier content script made it)."""
        path = os.path.join(MOD, rel)
        if rel not in self.files:
            if os.path.exists(path):
                self.lines(rel)
            else:
                self.files[rel] = [header, ""]

    def find_block(self, rel, btype, name):
        lines = self.lines(rel)
        hits = [(s, e) for t, n, s, e in inilib.parse_blocks("\n".join(lines))
                if t == btype and n.lower() == name.lower()]
        if len(hits) != 1:
            raise EditError(f"{rel}: {btype} {name} found {len(hits)} times")
        return hits[0]

    def block_text(self, rel, btype, name):
        s, e = self.find_block(rel, btype, name)
        return "\n".join(self.lines(rel)[s:e + 1])

    def file_of(self, btype, name):
        """Relative mod path of the file that defines a block (as the game reads it)."""
        key = (btype, name.lower())
        if key not in self.idx.blocks:
            raise EditError(f"{btype} {name} not found")
        rel = self.idx.blocks[key][0]
        # Index paths are lower case; find the real file name
        parts = rel.split("\\") if "\\" in rel else rel.split("/")
        for top in (MOD, BASE):
            cur, ok = top, True
            for p in parts:
                if not os.path.isdir(cur):
                    ok = False
                    break
                match = [x for x in os.listdir(cur) if x.lower() == p]
                if not match:
                    ok = False
                    break
                cur = os.path.join(cur, match[0])
            if ok:
                return os.path.relpath(cur, top).replace(os.sep, "/")
        raise EditError(f"cannot locate file {rel}")

    # ---------------------------------------------------------------- edits
    def tag(self, why):
        return f"; Reforged @content {self.feature}: {why}" if why else f"; Reforged @content {self.feature}"

    def append(self, rel, text):
        """Add new top-level blocks at the end of a file, in this feature's section."""
        lines = self.lines(rel)
        marker = f"; ==== Reforged content: {self.feature} ===="
        if marker not in lines:
            while lines and not lines[-1].strip():
                lines.pop()
            lines += ["", "", marker, ""]
        new = text.strip("\n").replace("\r\n", "\n").split("\n")
        for ln in new:
            m = re.match(r"^(\w+)\s+(\S+)\s*$", inilib.code_part(ln))
            if m and m.group(1) in inilib.TOP_TYPES and self.exists(m.group(1), m.group(2)):
                raise EditError(f"{m.group(1)} {m.group(2)} already exists")
        lines += new + [""]

    def exists(self, btype, name):
        if self.idx.has(btype, name):
            return True
        for lines in self.files.values():
            for t, n, _s, _e in inilib.parse_blocks("\n".join(lines)):
                if t == btype and n.lower() == name.lower():
                    return True
        return False

    def insert_before_end(self, btype, name, text, rel=None):
        """Add lines (modules, fields) at the end of an existing block."""
        rel = rel or self.file_of(btype, name)
        s, e = self.find_block(rel, btype, name)
        lines = self.lines(rel)
        new = text.strip("\n").replace("\r\n", "\n").split("\n")
        lines[e:e] = new
        return rel

    def set_field(self, btype, name, field, value, expect=None, why="", rel=None):
        """Replace a direct field of a block (depth 1). expect: old value (first token) or None."""
        rel = rel or self.file_of(btype, name)
        s, e = self.find_block(rel, btype, name)
        lines = self.lines(rel)
        depth, hits = 0, []
        for i in range(s + 1, e):
            c = inilib.code_part(lines[i])
            if c.lower() == "end":
                depth -= 1
                continue
            if depth == 0 and "=" in c and c.split("=", 1)[0].strip() == field:
                hits.append(i)
            if inilib.is_nested_open(c):
                depth += 1
        if len(hits) != 1:
            raise EditError(f"{btype} {name}: field {field} found {len(hits)} times")
        i = hits[0]
        old = inilib.code_part(lines[i]).split("=", 1)[1].strip()
        if expect is not None and old != expect:
            raise EditError(f"{btype} {name}: {field} is '{old}', expected '{expect}'")
        indent = re.match(r"^\s*", lines[i]).group(0)
        lines[i] = f"{indent}{field} = {value} {self.tag(why or f'was {old}')}"
        return old

    def set_module_field(self, btype, name, module_match, field, value, expect=None, why=""):
        """Replace a field inside the one module whose opener line matches module_match (regex)."""
        rel = self.file_of(btype, name)
        s, e = self.find_block(rel, btype, name)
        lines = self.lines(rel)
        starts = [i for i in range(s + 1, e) if re.search(module_match, inilib.code_part(lines[i]))]
        if len(starts) != 1:
            raise EditError(f"{btype} {name}: module /{module_match}/ found {len(starts)} times")
        depth, i = 1, starts[0] + 1
        while i < e and depth:
            c = inilib.code_part(lines[i])
            if c.lower() == "end":
                depth -= 1
            elif inilib.is_nested_open(c):
                depth += 1
            elif depth == 1 and "=" in c and c.split("=", 1)[0].strip() == field:
                old = c.split("=", 1)[1].strip()
                if expect is not None and old != expect:
                    raise EditError(f"{btype} {name}: {field} is '{old}', expected '{expect}'")
                indent = re.match(r"^\s*", lines[i]).group(0)
                lines[i] = f"{indent}{field} = {value} {self.tag(why or f'was {old}')}"
                return old
            i += 1
        raise EditError(f"{btype} {name}: {field} not found in module /{module_match}/")

    def set_slot(self, command_set, slot, button, replace=None, why=""):
        """Put a button in a CommandSet slot. The slot must be empty unless replace= names its button."""
        rel = f"{INI}/CommandSet.ini"
        s, e = self.find_block(rel, "CommandSet", command_set)
        lines = self.lines(rel)
        for i in range(s + 1, e):
            m = re.match(r"^\s*(\d+)\s*=\s*(\S+)", inilib.code_part(lines[i]))
            if m and int(m.group(1)) == slot:
                if replace is None or m.group(2).lower() != replace.lower():
                    raise EditError(f"{command_set} slot {slot} holds {m.group(2)}")
                lines[i] = f"  {slot} = {button} {self.tag(why or f'was {replace}')}"
                return
        if replace is not None:
            raise EditError(f"{command_set} slot {slot} is empty, expected {replace}")
        lines[e:e] = [f"  {slot} = {button} {self.tag(why)}"]

    def slots(self, command_set):
        text = self.block_text(f"{INI}/CommandSet.ini", "CommandSet", command_set)
        return {int(m.group(1)): m.group(2) for m in re.finditer(r"^\s*(\d+)\s*=\s*(\S+)", text, re.M)}

    def string(self, label, text):
        self.strings[label] = text

    # ---------------------------------------------------------------- save
    def save(self):
        for rel, lines in self.files.items():
            with open(os.path.join(MOD, rel), "w", encoding="latin-1", newline="") as f:
                f.write("\n".join(lines) + "\n")
        if self.strings:
            csf = csftool.CsfFile.load(CSF)
            added = sum(1 for k, v in self.strings.items() if csf.upsert(k, v))
            csf.save(CSF)
            print(f"generals.csf: {added} labels added, {len(self.strings) - added} updated")
        print(f"{self.feature}: wrote {len(self.files)} INI file(s)")


# ------------------------------------------------------------------------------------------------
# Cloning (reuses the faction generator's block builder)

import build as _factiongen  # noqa: E402  (tools/factiongen/build.py)


def side_of(text):
    m = re.search(r"^\s*Side\s*=\s*(\S+)", text, re.M)
    return m.group(1) if m else None


def clone_object(t, spec):
    """Build a new Object from a factiongen-style spec dict (clone, name, set, body, weapon_sets,
    prerequisites, remove_modules, add, display, command_set, tokens). Returns (text, button text or None)."""
    src = t.idx.get(spec.get("kind", "Object"), spec["clone"])
    side = side_of(src) or "Civilian"
    kind, name, text = _factiongen.build_block(t.idx, spec, side, {}, t.strings)
    btn = None
    if spec.get("button"):
        _k, _n, btn = _factiongen.build_button(t.idx, spec, side, t.strings)
    return text, btn


def clone_block(t, kind, src, new, tokens=None, fields=None):
    text = inilib.rename(t.idx.get(kind, src), src, new)
    if tokens:
        text = inilib.replace_tokens(text, tokens)
    if fields:
        text = inilib.set_fields(text, fields)
    return text

"""Build the Generals Reforged mod for a clean, unmodified Zero Hour 1.04 install.

This package runs on the retail game.exe: no custom engine, no launcher. It is
one archive, !GeneralsReforged.big, that goes into the Zero Hour folder. The
engine loads .big archives in case-insensitive alphabetical order and the first
copy of a file wins, so the "!" prefix makes it load before every retail
archive (and before language packs such as 00RussianZH.big). Deleting the
archive restores the retail game.

What it holds: everything in mod/ (data bug fixes, English text and voices,
graphics preset), except changes that need the Reforged engine. Those are
reverted to retail values here, see RETAIL_OVERRIDES. Engine-only features
(widescreen Hor+, group movement and formations, smooth high-fps rendering,
VeryHigh preset, engine bug fixes) are not in this package.

Usage:
  python tools/make-retail-mod.py [VERSION]
Output:
  release/GeneralsReforged-RetailMod/  and  release/GeneralsReforged-RetailMod-VERSION.zip
"""
import argparse
import filecmp
import os
import re
import shutil
import sys
import tempfile
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bigtool  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MOD_DIR = os.path.join(ROOT, "mod")
STAGE = os.path.join(ROOT, "build-release", "retail-stage")
OUT_DIR = os.path.join(ROOT, "release", "GeneralsReforged-RetailMod")
ARCHIVE_NAME = "!GeneralsReforged.big"

# (file in mod/, regex for the line, replacement, why). Each regex must match exactly once.
RETAIL_OVERRIDES = [
    (
        "Data/INI/GameData.ini",
        r"^(\s*MaxCameraHeight\s*=\s*)500\.0[^\r\n]*",
        r"\g<1>310.0 ; Reforged retail mod: retail value. 500 needs the Reforged engine's larger terrain draw area",
        "zoom-out 500 shows black, undrawn terrain on the retail exe",
    ),
]


def stage():
    if os.path.isdir(STAGE):
        shutil.rmtree(STAGE)
    shutil.copytree(MOD_DIR, STAGE)
    for rel, pattern, repl, why in RETAIL_OVERRIDES:
        path = os.path.join(STAGE, rel)
        with open(path, "r", encoding="latin-1", newline="") as f:
            text = f.read()
        new, count = re.subn(pattern, repl, text, flags=re.MULTILINE)
        if count != 1:
            sys.exit(f"override for {rel} matched {count} times (expected 1): {why}")
        with open(path, "w", encoding="latin-1", newline="") as f:
            f.write(new)
        print(f"retail override: {rel}: {why}")


def verify(archive):
    """Unpack the archive again and compare every file with the staged copy."""
    entries = bigtool.read_index(archive)
    staged = []
    for top, _dirs, files in os.walk(STAGE):
        for f in files:
            staged.append(os.path.relpath(os.path.join(top, f), STAGE).replace(os.sep, "\\"))
    if sorted(e[0].lower() for e in entries) != sorted(s.lower() for s in staged):
        sys.exit("verify: archive file list differs from the staged files")
    with tempfile.TemporaryDirectory() as tmp:
        bigtool.cmd_extract(argparse.Namespace(archive=archive, outdir=tmp, filter=None))
        for name in staged:
            a = os.path.join(STAGE, name.replace("\\", os.sep))
            b = os.path.join(tmp, name.replace("\\", os.sep))
            if not filecmp.cmp(a, b, shallow=False):
                sys.exit(f"verify: {name} differs after round trip")
    print(f"verify: {len(entries)} files round-trip byte for byte")


FIND_GAME = r"""set "HERE=%~dp0"
set "GAME="
if defined ZH_GAME_DIR set "GAME=%ZH_GAME_DIR%"
if not defined GAME if exist "%HERE%game-folder.txt" set /p GAME=<"%HERE%game-folder.txt"
if not defined GAME if exist "%HERE%WindowZH.big" set "GAME=%HERE%"
if not defined GAME if exist "%HERE%..\WindowZH.big" for %%I in ("%HERE%..") do set "GAME=%%~fI"
if not defined GAME for /f "tokens=2,*" %%A in ('reg query "HKLM\SOFTWARE\WOW6432Node\Electronic Arts\EA Games\Command and Conquer Generals Zero Hour" /v InstallPath 2^>nul ^| findstr /i "InstallPath"') do set "GAME=%%B"
if not defined GAME for /f "tokens=2,*" %%A in ('reg query "HKLM\SOFTWARE\Electronic Arts\EA Games\Command and Conquer Generals Zero Hour" /v InstallPath 2^>nul ^| findstr /i "InstallPath"') do set "GAME=%%B"
if not defined GAME goto notfound
if /i "%GAME:~-4%"==".exe" for %%I in ("%GAME%") do set "GAME=%%~dpI"
if "%GAME:~-1%"=="\" set "GAME=%GAME:~0,-1%"
if not exist "%GAME%\WindowZH.big" goto notfound
"""

NOT_FOUND = r"""
:notfound
echo Could not find your Command ^& Conquer Generals Zero Hour folder.
echo.
echo Fix: open game-folder.txt in this folder with Notepad and paste the full path of the
echo folder that contains WindowZH.big and INIZH.big, for example:
echo   C:\Program Files (x86)\Steam\steamapps\common\Command ^& Conquer Generals - Zero Hour
echo Then run this file again.
if not exist "%HERE%game-folder.txt" type nul > "%HERE%game-folder.txt"
pause
exit /b 1
"""

INSTALL = "@echo off\r\nsetlocal\r\nrem Copies !GeneralsReforged.big into your Zero Hour folder. Nothing else is changed.\r\n" + FIND_GAME + r"""
if not exist "%HERE%!GeneralsReforged.big" (
  echo !GeneralsReforged.big is missing next to this file. Extract the whole zip first.
  pause
  exit /b 1
)
copy /y "%HERE%!GeneralsReforged.big" "%GAME%\!GeneralsReforged.big" >nul
if errorlevel 1 (
  echo Copy failed. Right-click this file and choose "Run as administrator".
  pause
  exit /b 1
)
echo Installed Generals Reforged into:
echo   %GAME%
echo Start Zero Hour the normal way. To remove it, run Uninstall-Reforged.cmd.
pause
exit /b 0
""" + NOT_FOUND

UNINSTALL = "@echo off\r\nsetlocal\r\nrem Removes !GeneralsReforged.big from your Zero Hour folder.\r\n" + FIND_GAME + r"""
if not exist "%GAME%\!GeneralsReforged.big" (
  echo Generals Reforged is not installed in:
  echo   %GAME%
  pause
  exit /b 0
)
del "%GAME%\!GeneralsReforged.big"
if exist "%GAME%\!GeneralsReforged.big" (
  echo Could not delete it. Right-click this file and choose "Run as administrator".
  pause
  exit /b 1
)
echo Removed. Zero Hour is back to the original game.
pause
exit /b 0
""" + NOT_FOUND

README = """GENERALS REFORGED {version} - MOD FOR A CLEAN ZERO HOUR
======================================================

This is the Reforged game data as a normal mod. It runs on the original
C&C Generals Zero Hour 1.04 game. No custom game exe, no launcher.

You need your own installed copy of Zero Hour 1.04 (Steam or EA app,
"Command & Conquer The Ultimate Collection"). This package does not contain the game.

INSTALL
1. Install Zero Hour and start it once normally, then quit.
2. Right-click the zip -> Extract All.
3. Double-click Install-Reforged.cmd. It copies one file,
   !GeneralsReforged.big, into your Zero Hour folder.
   If it cannot find the game: Steam -> right-click the game -> Manage ->
   Browse local files, copy that folder's path (the folder with WindowZH.big),
   paste it into game-folder.txt next to the installer, save, run it again.
4. Start Zero Hour the normal way.

By hand: copy !GeneralsReforged.big into the Zero Hour folder (next to WindowZH.big).

UNINSTALL
Double-click Uninstall-Reforged.cmd, or delete !GeneralsReforged.big from the
Zero Hour folder. Nothing else was changed.

WHAT IS INCLUDED
- 70+ retail data bug fixes (INI, WND, map.ini, strings)
- Skirmish AI: spends money faster, rebuilds sooner, defends a wider area,
  Brutal AI gathers faster, China AIs now get their carpet bomb
- Balance: faster China tanks, cheaper and faster Hackers, better Sentry
  Drone, Paladin, Comanche and Hold the Line, weaker Anthrax Scud Storm.
  Full list: docs/ai-and-balance-changes.md in the source repository
- New content (full list: docs/content-additions.md in the source repository):
  * Soviet Union: a new playable side for human players (placeholder art:
    China models in Soviet red). The skirmish AI cannot play it, so don't
    give AI players "Random" while the mod is installed.
  * General's powers (Rank 3): USA Humvee Drop, China Napalm Strike,
    GLA Tunnel Ambush
  * Heroes start at Veteran; Burton and Kell detect stealth, Black Lotus heals
  * Super units, one at a time: Comanche Gunship (USA Airfield), Overlord
    Fortress (China Command Center), Marauder Warlord (GLA Command Center)
  * Experimental weapons: Laser Crusader (USA War Factory), EMP Trooper
    (China Barracks), Toxin Rocket Buggy (GLA Command Center)
  * Starting money choices $2,000, $100,000 and $1,000,000
- English text and voices (also on Russian repacks)
- High detail preset raised: more particles, longer tank tracks, heat haze

WHAT IS NOT INCLUDED (needs the Reforged engine, see the full release)
- 16:9 widescreen (Hor+ camera, UI without stretching)
- Farther zoom-out (stays at the retail limit here)
- Better group movement and Ctrl+F formations
- Smooth rendering at your monitor's refresh rate, VeryHigh detail preset
- Engine bug fixes, for example power plants and Supply Drop Zones under
  construction and Satellite Hack vision

ONLINE AND LAN
The mod changes game rules, so every player in a LAN game needs the same
mod installed. Players without it, or with another mod, will mismatch.
Remove the mod before playing online or with players on the original game.

If another mod also uses a "!" file name, the two can clash. Install one at a time.

Fan-made, non-commercial. Command & Conquer is a trademark of Electronic Arts.
Not affiliated with or endorsed by EA. Game data files remain EA's.
"""


def write_text(path, text, crlf=True):
    if crlf:
        text = text.replace("\r\n", "\n").replace("\n", "\r\n")
    with open(path, "w", encoding="latin-1", newline="") as f:
        f.write(text)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("version", nargs="?", default="v1.2")
    args = ap.parse_args()

    stage()
    if os.path.isdir(OUT_DIR):
        shutil.rmtree(OUT_DIR)
    os.makedirs(OUT_DIR)
    archive = os.path.join(OUT_DIR, ARCHIVE_NAME)
    bigtool.cmd_pack(argparse.Namespace(srcdir=STAGE, archive=archive))
    verify(archive)

    write_text(os.path.join(OUT_DIR, "Install-Reforged.cmd"), INSTALL)
    write_text(os.path.join(OUT_DIR, "Uninstall-Reforged.cmd"), UNINSTALL)
    write_text(os.path.join(OUT_DIR, "README.txt"), README.format(version=args.version))

    zip_path = os.path.join(os.path.dirname(OUT_DIR), f"GeneralsReforged-RetailMod-{args.version}.zip")
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for name in sorted(os.listdir(OUT_DIR)):
            z.write(os.path.join(OUT_DIR, name), os.path.join("GeneralsReforged-RetailMod", name))
    print(f"wrote {zip_path} ({os.path.getsize(zip_path)} bytes)")


if __name__ == "__main__":
    main()

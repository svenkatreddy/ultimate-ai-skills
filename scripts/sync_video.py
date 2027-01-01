#!/usr/bin/env python3
"""Refresh the bundled video skills from the npm dependency.

Usage: npm install && python3 scripts/sync_video.py

universal-video-skills is a real npm package, so this pack
depends on it the normal way instead of copying files out of a
git checkout. The dependency is pinned to an exact version in
package.json. This script copies its skills next to ours, flat,
so every video skill is discoverable on its own, and records
what it copied in video-sync.json.

The copy is gitignored. This repo depends on the package, it
does not re-publish its files as its own. Test and release
workflows run this sync so the published package contains
all 71 skills at the locked version.

Core means any platform, so the two platform skills in the
video package stay out: muse-video-2 belongs in the Muse
pack and muse-google-veo-web in the Gemini pack. Their
routes are stripped from the synced files below. If the
upstream wording changes and a strip stops matching, this
script fails loudly instead of shipping a dead route.
"""

import json
import shutil
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "node_modules" / "universal-video-skills"
SKILLS = ROOT / "skills"
MANIFEST = ROOT / "video-sync.json"
PLATFORM_SKILLS = {"muse-video-2", "muse-google-veo-web"}

# Exact upstream text that routes to a platform skill.
# Each entry must match, or the sync stops.
STRIPS = {
    "model-adapters/SKILL.md": [
        ("for Muse, Gemini/Veo, Sora", "for Gemini/Veo, Sora"),
        ("| Muse Video 2 (Meta) | `references/muse.md` | Multi-shot, references, extension, edits; full skill at `../muse-video-2/SKILL.md` |\n", ""),
    ],
    "model-adapters/references/gemini-veo.md": [
        ("\n## The web workflow\n\nFor the full browser-based loop (Flow project setup, credit budgeting,\nIngredients-to-Video, browser ops, full-duration QA), use the\n`muse-google-veo-web` skill: `../../muse-google-veo-web/`.\n", "\n"),
    ],
    "video-production/SKILL.md": [
        ("| Veo through Flow on the web | `../muse-google-veo-web/SKILL.md` as the backend step, inside the same gates |\n", ""),
        ("| Muse Video 2 | `../muse-video-2/SKILL.md` as the backend step: multi-shot clips, references, extension, edits, per-second cost |\n", ""),
        ("   `../model-adapters/SKILL.md` or\n   `../muse-google-veo-web/SKILL.md` or `../muse-video-2/SKILL.md`\n", "   `../model-adapters/SKILL.md`\n"),
    ],
}


def strip_platform_routes():
    sheet = SKILLS / "model-adapters" / "references" / "muse.md"
    if not sheet.is_file():
        raise SystemExit("expected model-adapters/references/muse.md to strip")
    sheet.unlink()
    for rel, pairs in STRIPS.items():
        path = SKILLS / rel
        text = path.read_text()
        for old, new in pairs:
            if old not in text:
                raise SystemExit(f"platform strip no longer matches in {rel}")
            text = text.replace(old, new)
        path.write_text(text)


def main():
    package_file = SOURCE / "package.json"
    if not package_file.is_file():
        print("node_modules/universal-video-skills not found. "
              "Run npm install first.", file=sys.stderr)
        return 2
    version = json.loads(package_file.read_text())["version"]
    old = []
    if MANIFEST.is_file():
        old = json.loads(MANIFEST.read_text()).get("skills", [])
    for name in old:
        target = SKILLS / name
        if target.is_dir():
            shutil.rmtree(target)
    names = []
    for folder in sorted((SOURCE / "skills").iterdir()):
        if folder.name in PLATFORM_SKILLS:
            continue
        if (folder / "SKILL.md").is_file():
            shutil.copytree(folder, SKILLS / folder.name)
            names.append(folder.name)
    strip_platform_routes()
    # Keep the old date when nothing changed, so re-running the
    # sync on a later day does not dirty the manifest. The
    # publish check depends on this being deterministic.
    synced = date.today().isoformat()
    if MANIFEST.is_file():
        previous = json.loads(MANIFEST.read_text())
        if previous.get("version") == version and previous.get("skills") == names:
            synced = previous.get("synced", synced)
    manifest = {
        "package": "universal-video-skills",
        "version": version,
        "skills": names,
        "synced": synced,
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"synced {len(names)} video skills from universal-video-skills {version}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

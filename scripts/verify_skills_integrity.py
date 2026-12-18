#!/usr/bin/env python3
"""Vérifie l'intégrité des 120 compétences par rapport au manifeste SHA-256.

Usage:
    python scripts/verify_skills_integrity.py            # compare au manifeste
    python scripts/verify_skills_integrity.py --update   # régénère le manifeste

Le manifeste de référence est `docs/agent-skills/audit/skills-manifest.json`.
Toute divergence (fichier modifié, ajouté ou supprimé) est signalée. Une
modification d'une compétence doit être explicitement autorisée avant de
régénérer le manifeste.
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / ".agents" / "skills"
MANIFEST_PATH = ROOT / "docs" / "agent-skills" / "audit" / "skills-manifest.json"


def hash_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build_manifest() -> dict:
    skills = {}
    for d in sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir() and (p / "SKILL.md").is_file()):
        files = {}
        for f in sorted(p for p in d.rglob("*") if p.is_file()):
            files[f.relative_to(d).as_posix()] = hash_file(f)
        skills[d.name] = {"files": files}
    return {"version": 1, "generated": "2026-12-16", "root": ".agents/skills", "skills": skills}


def main() -> int:
    if "--update" in sys.argv:
        MANIFEST_PATH.write_text(
            json.dumps(build_manifest(), indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        print(f"Manifeste régénéré : {MANIFEST_PATH}")
        return 0

    if not MANIFEST_PATH.is_file():
        print(f"Manifeste introuvable : {MANIFEST_PATH}", file=sys.stderr)
        return 2

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    expected = manifest["skills"]
    current = build_manifest()["skills"]

    problems = []
    for name in sorted(set(expected) | set(current)):
        exp = expected.get(name)
        cur = current.get(name)
        if exp is None:
            problems.append(f"{name}: compétence absente du manifeste (ajoutée ?)")
            continue
        if cur is None:
            problems.append(f"{name}: compétence supprimée")
            continue
        exp_files = exp["files"]
        cur_files = cur["files"]
        for rel in sorted(set(exp_files) | set(cur_files)):
            if rel not in exp_files:
                problems.append(f"{name}: fichier ajouté : {rel}")
            elif rel not in cur_files:
                problems.append(f"{name}: fichier supprimé : {rel}")
            elif exp_files[rel] != cur_files[rel]:
                problems.append(f"{name}: fichier modifié : {rel}")

    total = len(current)
    files = sum(len(v["files"]) for v in current.values())
    if problems:
        print(f"INTÉGRITÉ ROMPUE — {len(problems)} divergence(s) :")
        for p in problems:
            print(f"  - {p}")
        return 1

    print(f"Intégrité vérifiée : {total} compétences, {files} fichiers, aucun écart.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

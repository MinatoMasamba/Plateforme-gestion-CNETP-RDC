#!/usr/bin/env python3
"""Valide la bibliothèque de compétences partagée du projet."""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
SKILLS_DIR = ROOT / ".agents" / "skills"
POINTER_FILES = ("CLAUDE.md", "GEMINI.md", "DEEPSEEK.md")
LINK_DIRS = (".claude/skills", ".deepcode/skills")
MAX_LINES = 500
SKILL_ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

SECRET_PATTERNS = (
    re.compile(r"sk-[A-Za-z0-9_-]{20,}"),
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
)

FORBIDDEN_PATTERNS = (
    (re.compile(r"(?:curl|wget)[^\n|]*\|\s*(?:ba)?sh", re.I), "téléchargement et exécution distante"),
    (re.compile(r"\beval\s*\("), "utilisation de eval()"),
    (re.compile(r"/home/[A-Za-z0-9_.-]+/"), "chemin absolu personnel"),
    (re.compile(r"[A-Za-z]:\\\\Users\\\\", re.I), "chemin Windows absolu"),
    (re.compile(r"file://"), "lien file://"),
)

SCRIPT_RISK_PATTERNS = (
    (re.compile(r"(?:curl|wget)[^\n|]*\|\s*(?:ba)?sh", re.I), "téléchargement/exécution distante"),
    (re.compile(r"\brm\s+-rf\s+/(?:\s|$|\*)"), "suppression racine"),
    (re.compile(r"os\.system\s*\("), "os.system()"),
    (re.compile(r"subprocess\.(?:run|Popen|call)"), "subprocess"),
    (re.compile(r"eval\s*\("), "eval()"),
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "clé privée"),
    (re.compile(r"sk-[A-Za-z0-9_-]{20,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}"), "secret probable"),
)


def parse_frontmatter(text: str) -> tuple[dict, str, list[str]]:
    errors: list[str] = []
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text, ["frontmatter absent : le fichier doit commencer par ---"]
    end = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end = idx
            break
    if end is None:
        return {}, text, ["frontmatter non fermé par ---"]
    raw = "\n".join(lines[1:end])
    body = "\n".join(lines[end + 1 :])
    try:
        data = yaml.safe_load(raw) or {}
    except yaml.YAMLError as exc:
        return {}, body, [f"frontmatter YAML invalide : {exc}"]
    if not isinstance(data, dict):
        return {}, body, ["frontmatter doit être un mapping YAML"]
    return data, body, errors


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def scan_text(text: str, patterns) -> list[str]:
    findings: list[str] = []
    for pattern, label in patterns:
        if pattern.search(text):
            findings.append(label)
    return findings


def validate_skill(skill_dir: Path) -> tuple[list[str], list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    scripts: list[str] = []
    skill_file = skill_dir / "SKILL.md"
    label = skill_dir.name

    if not SKILL_ID_RE.match(label) or len(label) > 64:
        errors.append(f"{label}: identifiant invalide (kebab-case minuscule, 1-64 caractères)")
    if not skill_file.is_file():
        errors.append(f"{label}: SKILL.md manquant")
        return errors, warnings, scripts

    text = skill_file.read_text(encoding="utf-8")
    lines = text.splitlines()

    frontmatter, body, fm_errors = parse_frontmatter(text)
    errors.extend(f"{label}: {msg}" for msg in fm_errors)

    name = frontmatter.get("name")
    if not name:
        errors.append(f"{label}: champ frontmatter 'name' requis")
    elif name != label:
        errors.append(f"{label}: 'name' ({name}) doit être identique au dossier")
    if not isinstance(name, str) or not SKILL_ID_RE.match(str(name or "")):
        if name:
            warnings.append(f"{label}: 'name' devrait être en kebab-case minuscule")

    description = frontmatter.get("description")
    if not description or not isinstance(description, str):
        errors.append(f"{label}: champ frontmatter 'description' requis")
    elif len(description) > 1024:
        errors.append(f"{label}: description trop longue ({len(description)} > 1024)")

    metadata = frontmatter.get("metadata")
    if metadata is None:
        warnings.append(f"{label}: bloc metadata absent (source, commit, licence, audit)")
    elif not isinstance(metadata, dict):
        errors.append(f"{label}: metadata doit être un mapping")
    else:
        for key in ("source", "audit"):
            if not metadata.get(key):
                warnings.append(f"{label}: metadata.{key} absent")
        if not metadata.get("license") and not frontmatter.get("license"):
            warnings.append(f"{label}: licence absente (license ou metadata.license)")
        if "commit" not in metadata:
            warnings.append(f"{label}: metadata.commit absent")

    is_local = isinstance(metadata, dict) and metadata.get("source") == "cnetp"
    if len(lines) > MAX_LINES:
        message = f"{label}: SKILL.md dépasse {MAX_LINES} lignes ({len(lines)})"
        if is_local or metadata is None:
            errors.append(message)
        else:
            warnings.append(f"{message} (skill externe volumineux)")

    for msg in scan_text(body, FORBIDDEN_PATTERNS):
        message = f"{label}: motif interdit détecté ({msg})"
        if is_local or metadata is None:
            errors.append(message)
        else:
            warnings.append(f"{message} (skill externe audité)")
    for pattern in SECRET_PATTERNS:
        if pattern.search(body):
            errors.append(f"{label}: secret probable détecté dans SKILL.md")
            break

    scripts_dir = skill_dir / "scripts"
    if scripts_dir.is_dir():
        for script in sorted(p for p in scripts_dir.rglob("*") if p.is_file()):
            rel = script.relative_to(skill_dir).as_posix()
            scripts.append(f"{rel} sha256={sha256_file(script)}")
            try:
                script_text = script.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                warnings.append(f"{label}: script illisible {rel}")
                continue
            for msg in scan_text(script_text, SCRIPT_RISK_PATTERNS):
                warnings.append(f"{label}: script {rel} contient {msg} (audit requis)")
        if isinstance(metadata, dict) and not metadata.get("audit"):
            errors.append(f"{label}: scripts présents sans metadata.audit")
        if isinstance(metadata, dict) and not metadata.get("source"):
            errors.append(f"{label}: scripts présents sans metadata.source")

    for nested in skill_dir.rglob("SKILL.md"):
        if nested != skill_file:
            warnings.append(f"{label}: SKILL.md imbriqué ignoré par la découverte ({nested.relative_to(skill_dir)})")

    openai_yaml = skill_dir / "agents" / "openai.yaml"
    if openai_yaml.is_file():
        try:
            data = yaml.safe_load(openai_yaml.read_text(encoding="utf-8")) or {}
            if not isinstance(data, dict) or "interface" not in data:
                warnings.append(f"{label}: agents/openai.yaml sans clé 'interface'")
        except yaml.YAMLError as exc:
            errors.append(f"{label}: agents/openai.yaml invalide ({exc})")

    return errors, warnings, scripts


def validate_pointer(path: Path) -> list[str]:
    errors: list[str] = []
    if not path.is_file():
        return [f"{path.name}: fichier pointeur manquant"]
    text = path.read_text(encoding="utf-8")
    for needle in ("AGENTS.md", ".agents/skills", "docs/agent-skills/CATALOG.md"):
        if needle not in text:
            errors.append(f"{path.name}: doit référencer {needle}")
    return errors


def validate_links(skills: list[str], skip_links: bool) -> list[str]:
    errors: list[str] = []
    if skip_links:
        return errors
    canonical = SKILLS_DIR.resolve()
    for rel_target in LINK_DIRS:
        target_dir = ROOT / rel_target
        if not target_dir.is_dir():
            errors.append(f"{rel_target}: dossier de liens manquant (lancer scripts/setup_agent_skills.sh)")
            continue
        for name in skills:
            link = target_dir / name
            expected = canonical / name
            if not link.is_symlink():
                errors.append(f"{rel_target}/{name}: lien symbolique manquant")
            elif link.resolve() != expected:
                errors.append(f"{rel_target}/{name}: cible incorrecte ({link.resolve()})")
        expected_names = set(skills)
        for entry in target_dir.iterdir():
            if entry.name in expected_names:
                continue
            if entry.is_symlink():
                errors.append(f"{rel_target}/{entry.name}: lien orphelin")
            elif entry.name not in {".gitkeep"}:
                errors.append(f"{rel_target}/{entry.name}: entrée inattendue (copie au lieu d'un lien)")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skip-links", action="store_true", help="ne pas vérifier les liens Claude/Deep Code")
    parser.add_argument("--show-scripts", action="store_true", help="afficher les empreintes des scripts")
    args = parser.parse_args()

    errors: list[str] = []
    warnings: list[str] = []
    all_scripts: dict[str, list[str]] = {}

    if not SKILLS_DIR.is_dir():
        print("ERREUR: .agents/skills est introuvable", file=sys.stderr)
        return 1

    skill_dirs = sorted(
        p for p in SKILLS_DIR.iterdir() if p.is_dir() and not p.name.startswith(".")
    )
    names = [p.name for p in skill_dirs]
    if len(names) != len(set(names)):
        errors.append("identifiants de skills en doublon")

    for skill_dir in skill_dirs:
        skill_errors, skill_warnings, scripts = validate_skill(skill_dir)
        errors.extend(skill_errors)
        warnings.extend(skill_warnings)
        if scripts:
            all_scripts[skill_dir.name] = scripts

    for rel in POINTER_FILES:
        errors.extend(validate_pointer(ROOT / rel))

    errors.extend(validate_links(names, args.skip_links))

    print(f"Skills analysés : {len(skill_dirs)}")
    if args.show_scripts and all_scripts:
        print("\nScripts détectés :")
        for name, scripts in sorted(all_scripts.items()):
            for entry in scripts:
                print(f"  {name}: {entry}")
    if warnings:
        print(f"\nAvertissements ({len(warnings)}) :")
        for warning in warnings:
            print(f"  - {warning}")
    if errors:
        print(f"\nErreurs ({len(errors)}) :", file=sys.stderr)
        for error in errors:
            print(f"  - {error}", file=sys.stderr)
        return 1

    print("OK: bibliothèque de compétences valide")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

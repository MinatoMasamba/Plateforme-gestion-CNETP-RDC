"""Capturer une page locale et mesurer des anomalies sans juger son esthétique."""

import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import Error, sync_playwright


def capture(browser, mission, folder, name, size):
    width, height = size
    page = browser.new_page(viewport={"width": width, "height": height})
    page.set_default_timeout(10000)
    issues = []
    result = {"format": size, "alertes": issues, "inspection_visuelle": False}
    # Ne pas exporter les URL, paramètres ou messages susceptibles de contenir des secrets.
    page.on("pageerror", lambda _: issues.append("Exception JavaScript"))
    page.on("console", lambda msg: issues.append("Erreur console") if msg.type == "error" else None)
    page.on("requestfailed", lambda req: issues.append(f"Échec réseau ({req.resource_type})"))
    page.on("response", lambda res: issues.append(f"HTTP {res.status} ({res.request.resource_type})")
            if res.status >= 400 else None)
    try:
        response = page.goto(mission["url"], wait_until="domcontentloaded", timeout=30000)
        if not response or not response.ok or page.url != mission["url"]:
            issues.append("Page inattendue ou inaccessible")
            return result
        page.locator(mission["repere"]).wait_for(state="visible")
        page.wait_for_function("document.fonts.status === 'loaded' && document.readyState === 'complete'")
        result["debordement_px"] = page.evaluate(
            "Math.max(0, document.documentElement.scrollWidth - document.documentElement.clientWidth)"
        )
        if result["debordement_px"]:
            issues.append("Débordement horizontal")
        path = folder / f"{name}.png"
        page.screenshot(path=path, full_page=True, animations="disabled")
        result["capture"] = str(path)
    except Error as exc:
        issues.append(f"{type(exc).__name__} — vérifier la page, le repère et les ressources")
    finally:
        page.close()
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mission", type=Path)
    parser.add_argument("passe", help="Nom inédit du dossier dans reports/design")
    args = parser.parse_args()
    mission = json.loads(args.mission.read_text(encoding="utf-8"))
    url = urlsplit(mission["url"])
    if url.scheme not in ("http", "https") or url.hostname not in ("localhost", "127.0.0.1", "::1") or url.username is not None:
        parser.error("Utiliser une URL locale sans identifiants")
    formats = mission["formats"]
    if not {"ordinateur", "mobile"}.issubset(formats) or not mission["repere"].strip():
        parser.error("Préciser les formats ordinateur et mobile et un repère visible unique")
    if not all(re.fullmatch(r"[a-zA-Z0-9_-]+", key) for key in [args.passe, *formats]):
        parser.error("Nom de passe ou format invalide")
    folder = Path("reports/design") / args.passe
    folder.mkdir(parents=True, exist_ok=False)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        results = {key: capture(browser, mission, folder, key, size) for key, size in formats.items()}
        browser.close()
    report = folder / "mesures.json"
    report.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(report)
    return int(any(item["alertes"] for item in results.values()))


if __name__ == "__main__":
    raise SystemExit(main())

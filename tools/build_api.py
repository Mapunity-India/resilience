"""Build the public API payload, one file per city.

The page and this payload come from the same data and the same advisory file, so
the sentences City Latte prints are the sentences we issue. Nothing here composes
public-health language out of fields: the advisory text is copied verbatim.

Run: python tools/build_api.py
Out: api/city/<slug>.json
"""

import json
import pathlib
from datetime import datetime, timezone

ROOT = pathlib.Path(__file__).resolve().parent.parent
SCHEMA_VERSION = 1


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def main():
    advisories = load("data/advisories.json")
    out_dir = ROOT / "api" / "city"
    out_dir.mkdir(parents=True, exist_ok=True)

    cities = sorted((ROOT / "data" / "city").glob("*.json"))
    built = []

    for path in cities:
        if path.name.startswith("_"):
            continue  # _template.json
        c = json.loads(path.read_text(encoding="utf-8"))
        hazards = {h["id"]: h for h in c.get("hazards", [])}

        # --- triggers, with the advisory resolved to the level in force ---
        triggers = []
        for t in c.get("status", {}).get("triggers", []):
            adv = advisories.get("triggers", {}).get(t["id"]) or {}
            levels = adv.get("levels") or {}
            level = (hazards.get(t["id"]) or {}).get("level")
            # the same fallback the page uses: the named level, else the first
            key = level if level in levels else (next(iter(levels), None))
            std = levels.get(key) or {}
            triggers.append({
                "id": t["id"],
                "label": adv.get("label"),
                "state": t.get("state"),
                "level": key,
                "evidence": t.get("evidence"),
                "advisory": {
                    "officials": list(std.get("officials") or []),
                    "public": list(std.get("public") or []),
                },
            })

        air = c.get("air") or {}
        stations = air.get("stations") or []
        reporting = [s for s in stations if s.get("aqi") is not None]

        payload = {
            "schema_version": SCHEMA_VERSION,
            "generated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
            "city": {
                "slug": c.get("slug"),
                "name": c.get("city"),
                "authority": c.get("authority"),
                "area_km2": c.get("area_km2"),
                "wards": c.get("wards"),
                "bounds": c.get("bounds"),
            },
            # the whole advisory map, keyed by trigger and level, exactly as the
            # page's own renderer reads it. The per-trigger block below carries the
            # level in force; this carries every level, for renderers that resolve
            # the level themselves
            "advisories": {
                "version": advisories.get("version"),
                "note": advisories.get("note"),
                "rules": advisories.get("rules"),
                "triggers": advisories.get("triggers"),
            },
            "status": {
                "as_of": c.get("status", {}).get("as_of"),
                "source": c.get("status", {}).get("source"),
                "in_force": [t["id"] for t in triggers if t["state"] == "on"],
                "triggers": triggers,
            },
            "air": {
                "as_of": air.get("as_of"),
                "range": air.get("range"),
                "worst": air.get("worst"),
                "stations_reporting": len(reporting),
                "stations_total": len(stations),
                "note": air.get("note"),
                "source": air.get("source"),
                "stations": stations,
            },
            "reservoirs": c.get("reservoirs"),
            "forecast": c.get("forecast"),
            "climate": c.get("climate"),
            "events": c.get("events"),
            "plan": c.get("plan"),
            "hazards": c.get("hazards"),
            "assets": c.get("assets"),
            "map": {
                "kind": "svg-path",
                "note": ("Pre-projected drawing in the page's own coordinates, not "
                         "geodetic geometry: outline is an SVG path in a viewBox of "
                         "the given width and height, and sites are points in that "
                         "same space. bounds is the real lat/lon box."),
                "viewBox": [c["map"].get("w"), c["map"].get("h")],
                "outline_path": c["map"].get("outline"),
                "sites": c["map"].get("sites"),
                "caption": c["map"].get("caption"),
                "bounds": c.get("bounds"),
            },
        }

        out = out_dir / (c["slug"] + ".json")
        out.write_text(json.dumps(payload, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        built.append((out, len(reporting), len(stations)))

    for out, rep, tot in built:
        print("wrote %s (%d KB) air %d of %d reporting"
              % (out.relative_to(ROOT), out.stat().st_size // 1024, rep, tot))


if __name__ == "__main__":
    main()

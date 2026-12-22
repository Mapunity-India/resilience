# The city payload

One JSON object per city, built from the same data that renders `cities.html`, and
committed in the same run. If the page says it, the payload says it, in the same
words.

**Endpoint**

```
/api/city/<slug>.json
```

Today that is `/api/city/bengaluru-south.json`. Served with
`Access-Control-Allow-Origin: *` and `Cache-Control: no-cache, must-revalidate`.
Open, read-only, no key.

Rebuilt three times a day, roughly 07:35, 12:35 and 18:35 IST, by the same run that
refreshes the page. `tools/build_api.py` writes it; `tools/air_update.py` calls that
script, so the payload cannot lag the page.

**Stability**

`schema_version` is `1`. Within a version, changes are additive: fields may be
added, and no existing field changes meaning or disappears. A breaking change
bumps the version.

**Two timestamps, and they are not the same thing**

| field | means |
|---|---|
| `generated_at` | when this payload was built, UTC, ISO 8601 |
| `status.as_of`, `air.as_of`, `reservoirs.as_of`, … | when *that source* reported, IST |

The block timestamps lag the build: air by an hour or two, reservoirs by a day.
Do not read `generated_at` as the data's time.

**What is in it**

| key | contents |
|---|---|
| `city` | slug, name, authority, area, wards, lat/lon bounds |
| `advisories` | the whole advisory map: every trigger, every level, officials and public sentences |
| `status` | `as_of`, `source`, `in_force` (ids), and `triggers` |
| `air` | range, worst station, `stations_reporting` / `stations_total`, per-station readings |
| `reservoirs` | basin total and capacity in TMC, percent, the four dams, sources and their dates |
| `forecast` | three days of rain and temperature, with the model's date |
| `climate` | monthly normals: rainfall, mean daily max and min, the two monsoon seasons |
| `events` | past events with their timeline |
| `plan` | the climate action plan: thrusts, actions, budgeted works |
| `hazards` | hazard register, with the level in force where one is set |
| `assets` | the infrastructure table |
| `map` | see below |

**Two ways to reach the words**

`advisories` is the full map, keyed by trigger and level — the same shape the page's
own renderer reads. Use it if you resolve the level yourself:

```json
"advisories": {
  "version": 1,
  "rules": ["…"],
  "triggers": {
    "air-quality": {
      "label": "Air quality",
      "levels": {
        "Moderate": { "officials": ["…"], "public": ["…"] },
        "Poor": { "…": "…" }
      }
    }
  }
}
```

`status.triggers[].advisory` is the same text **already resolved** to the level in
force, so you do not have to decide which level applies. Both are generated from
`data/advisories.json` in the same build; neither is ever composed.

**Triggers carry the words**

Each entry in `status.triggers` is:

```json
{
  "id": "air-quality",
  "label": "Air quality",
  "state": "on",
  "level": "Moderate",
  "evidence": "Worst of the 7 stations reporting inside the corporation: …",
  "advisory": {
    "officials": ["…", "…", "…"],
    "public": ["…", "…", "…"]
  }
}
```

`advisory.officials` and `advisory.public` are **verbatim** the sentences the page
prints, resolved to the level in force. They are issued unchanged for a given
trigger and level — the same situation always gets the same words. Consumers print
them; consumers do not compose them.

A trigger with `state: "off"` still carries its advisory, for the level that would
apply. Show it or not, as you prefer.

**`stations_reporting` is not optional context**

`air.range` is computed from reporting stations only. A range of `121 to 121` means
**one station reported**, not a uniform city. Read `stations_reporting` before
drawing any conclusion from the range.

**The map is a drawing, not geography**

`map.kind` is `svg-path`. `map.outline_path` is an SVG path and `map.sites` are 28
points with `x`, `y` and `ha`, all in the `map.viewBox` coordinate space of
`[640, 363.3]`. These are **not** latitude and longitude, and cannot be placed on a
tile map without the projection.

`map.bounds` is the real lat/lon box. If you want to draw the boundary yourself,
say so: the source outline exists as GeoJSON (`data/bscc-boundary.geojson`, 3,381
points) and can be published. The 28 site points are held only in projected
coordinates today, so their lat/lon would have to be recovered first.

**Units**

TMC for storage, mm for rainfall, °C for temperature, AQI on the CPCB 0–500 scale,
hectares for site area, km² for city area.

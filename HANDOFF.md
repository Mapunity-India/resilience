# Resilience: handoff to its own working thread

This note carries everything a fresh conversation needs to pick up the Resilience
work without the District Mocha history in the way. Read it first, then work from
the repository, not from memory.

## What this is

Resilience is a site at **resilience.mapunity.com** that puts climate exposure on a
map for India, and doubles as a live tracker when a storm is running. It is a
separate project from District Mocha and City Latte, with its own repository, its
own changelog and its own releases. The only thread between them is the Public AI
page, which carries a card linking here.

## Where everything lives

    repository   github.com/Mapunity-India/resilience   (branch main, public)
    live site    resilience.mapunity.com
    site root    index.html, events/, data/, logos/, tools/, changelog.json

The page set: an index with the country map and the event list, and event pages
under `events/` for Akvan, Murasu, Arnab and El Nino. A new storm gets a new page
under `events/` and a row on the index.

## How work is done here

Every change is logged. `changelog.json` holds one entry per change with a
fingerprint test, and `tools/verify_changelog.py` proves the tree still contains
what the log claims. Run it before every commit; a change with no entry is a
change that will be lost without trace at the next sandbox reset.

Every commit goes to main. Releases are cut deliberately, not on every commit:
`tools/package.py` makes a full archive and a patch from a named base, and the
manifests under `tools/manifests` record what each release contained. The current
line is r005; the next is r006.

Two checks before committing anything that touches a page:

    python3 tools/check_html.py      # page shape unchanged, cards not bloated
    python3 tools/verify_changelog.py

## Rules that came from mistakes, not from theory

- **Never invent a coordinate.** A position is recorded only when the bulletin
  states a latitude and longitude. Distances from a port are not a position, and
  a forecast table is not a position. Where a place name is all there is, derive
  the coordinate from the named place and say so in the entry.
- **A scheduled run always commits something**, including a run-log line. Silence
  is indistinguishable from failure.
- **The map draws from the record.** Nothing about a storm's position or forecast
  is hard-coded in the page. The corridor lives in `data/observations.json` as a
  list of points along the coast, and both the build and the runtime redraw read
  it from there. A constant in the drawing code is a bug waiting for the forecast
  to move.
- **Name a storm by its peak, describe it by its current state.** IMD titles its
  reports by the highest category reached, even when the storm weakened before
  the coast: the Vardah report is a very severe cyclonic storm although it
  crossed as a severe one. Live pages carry the current descriptor; a retired
  page takes the peak. `tools/retire_event.py` does that switch.
- **Cards beside the map stay short.** The grid takes its height from the tallest
  card, so one long paragraph stretches the map. The four cards in that grid are
  held to 70 words by `check_html.py`; the timeline cards below are not counted.
- **LIVE is a claim, not decoration.** When an event is over, the marker comes off
  and the row reads as a date range. Murasu and Arnab show what a retired row
  looks like.

## The tools, and what each is for

    tools/fetch_image.py     IMD INSAT frame, cropped to the Bay, station codes and
                             markers stripped; --keep landfall saves a permanent copy
    tools/fetch_position.py  the observation record and the marker drawing
    tools/export_track.py    the track as CSV
    tools/set_event.py       the storm's descriptor, and with it the title
    tools/postevent.py       the record of what the storm did after it crossed:
                             deaths, shelters, crop, rainfall, appended with sources
    tools/add_landfall.py    one more dot on the index map's landfall layer
    tools/retire_event.py    close a live event: peak name, LIVE off, row as a range
    tools/check_html.py      page shape and card length
    tools/verify_changelog.py
    tools/package.py         full archive, patch, and a check

## Where Akvan stands

It crossed the south Odisha and north Andhra coast close to Gopalpur between
07:30 and 08:30 on 20 November 2026 as a cyclonic storm with 70 to 80 kmph
gusting 90, having weakened from severe the night before. It is in the
observation record, on the landfall layer at 19.2N 84.8E, and in the post-event
record. A three-hourly job runs until noon on 22 November, when its last run
retires the event: the page becomes Severe Cyclonic Storm Akvan, the LIVE marker
comes off the index row, and the job deletes itself.

The page keeps its live content after retirement, frozen at what it held when the
storm crossed. Deaths, shelters and crop loss are deliberately not on it yet;
they arrive over weeks, and `postevent.py` is where they go when they do.

## The Cities page

`cities.html` is one page per city, generated from `data/city/*.json` by
`tools/build_city.py`. Add a city by adding a file; with one file the page renders
it directly, with more than one it renders a chooser. Bengaluru South is the only
city so far.

The page reads in this order: the trigger row (what needs action today, and when
it was checked), five cards in two rows (historical data beside the forecast and
air quality, then the season beside the reservoirs), then Triggers and responses,
then the climate action plan. The map and events row came off the page on 3 Dec;
its outline and event list are still in the city file, so it can go back.

### Where each reading comes from

    rain        IMD district rainfall summary, mausam.imd.gov.in/bengaluru/mcdata/
                cum_stats.pdf, parsed with pdftotext -layout
    reservoirs  basin total from water.karnataka.gov.in/ReservoirPublic.aspx,
                per-dam figures from tnagriculture.in/ARS/home/reservoir; the
                KWRIS per-dam endpoint returns 500 and its documented paths 404
    forecast    Open-Meteo, daily precipitation_sum and temperature_2m_max/min
    air         Mugilu, mugilu.live, which mirrors CPCB and Airnet (CSTEP) via the
                OAQ broker; near?lat=&lon=&n= gives the nearest stations with AQI.
                Ask from 12.8889,77.5949, the centroid of data/bscc-boundary.geojson,
                with n=40, then keep only what tools/inside_boundary.py calls inside
                the corporation. A radius was used once and was wrong: it dropped
                Kaikondrahalli and Jayanagar and kept stations from the north.

Mugilu also returns heat, rain, the official NDMA/IMD warning and the ERA5 heat
anomaly in one call, so three of the four triggers can be refreshed together. The
sandbox cannot reach mugilu.live from the shell; the fetch tool can, and a browser
can. `c/{lat},{lon}.json` needs a literal comma in the URL, which the fetch tool
splits, so use `near?lat=&lon=` for now.

### Rules that came from mistakes here

- **A stale reading is worse than no reading.** The reservoir card stays blank
  rather than showing yesterday's number, and the air card says when it was last
  read instead of presenting an old figure as current.
- **"Checked" means when the check was made**, not when the reading was taken. The
  row draws on four sources read at different hours, and each trigger's own time
  lives in its evidence.
- **A levelled rule shows its levels, not its first rung.** Air quality is "above
  100" across four bands, not "101 to 200"; the same error had the rainfall card
  headed with the yellow band alone.
- **A flat rule carries its condition in `trigger`; a levelled one in `levels`.**
  The renderer reads both, and the word undefined in a card head means it read
  neither.
- **The trigger row sets off real actions**, so automation should write readings
  and let the page's rules decide the state, or have a person confirm anything
  that goes on.
- **Every change is logged** in `changelog.json` with a fingerprint that must exist
  in the built file. JS-built strings ("Cauvery Reservoirs", "rt-0") fail as
  fingerprints; use text that survives into the HTML.
- **Check the built file, not the stylesheet.** Alignment and layout claims are
  worth nothing until measured in the render.
- **Fetch before you build or deliver.** Two writers reach `main`: a person in a
  session and the three-times-daily check. A clone left from earlier in the day
  builds a page that is a day-part out of date while `main` already carries a newer
  reading, which is how the preview came to show 07:35 while GitHub held 13:54.
- **`changelog.json` is written with an indent of two.** A session that writes it
  with any other indent rewrites every line and buries the real change in a diff of
  thirteen thousand lines.

### What is still open

- Nothing on the site links to `cities.html`; it is reachable by URL only.
- **GitHub Actions schedules do not fire on this repository.** On 10 Dec the
  workflow was active, Actions were on, the file was on `main` — and every scheduled
  slot passed in silence: 07:30 and 12:30 for `air.yml`, and both 18:00 and 18:30 for
  a canary workflow whose only job was to print the time. Every run that ever
  happened was push-triggered. Do not rebuild the schedule on the assumption that it
  will start working; find out why first, with a canary.
- **Air therefore runs on the agent cron**, at 07:30, 12:30 and 18:30, with
  `tools/air_update.py` doing the writing. The agent fetches
  `mugilu.live/near?lat=12.8889&lon=77.5949&n=12`, saves the body, runs the script,
  checks and pushes. That takes about a minute, because the model never reads the
  feed. Twelve stations is enough: all seven inside the boundary are among the
  nearest twelve from the centroid, the furthest at 9.9 km.
- **`.github/workflows/air.yml` stays as a manual tool.** Its `push` trigger fires
  when the workflow file itself changes, and `workflow_dispatch` works if someone
  presses the button; both have run, in 12 to 13 seconds. The schedule entry is kept
  for when the scheduling problem is solved, not because it works.
- **The agent cron is for the daily sources only.** Cron
  01M8S6XV2XK8S9XMEYW2VRP6HY now runs once, at 07:45 IST, for rain, reservoirs and
  forecast, and leaves air alone. Those three need judgement — a PDF, a portal that
  returns 500, a per-dam table that has to be read against a basin total — which is
  what a model is for. Air does not.
- **Why the split.** Through 9 Dec the agent ran air three times a day and it went
  wrong repeatedly: an 81-minute mid-day run killed on a model timeout, and an
  evening run that reported success having committed nothing. Fetching one JSON and
  writing six numbers should not involve a model at all.
- **No changelog entry per reading.** A reading is not a change to the page. Entries
  that fingerprinted a clock time broke every few hours, because the page's
  timestamp moves; fingerprints must be fixed phrases.

## Open questions

- **Netlify.** Pushes reach GitHub reliably, but the published site has at times
  served an older build while the record beside it was current. A `_headers` file
  now sets the HTML and JSON to revalidate. If a change is on main but not on the
  site, check the deploy list before assuming the code is wrong.
- **Heat** needs a data.gov.in key, and there is no machine-readable national
  district classification for landslide, which is why landslides came off the map.
- **The Places card** and the standing link from the Public AI page are still
  undecided.

## House style

No em-dashes in prose written for Ashwin; en-dashes inside the site are fine.
Numbers in Indian conventions: lakh and crore, metric, IST, dates as dd/mm/yyyy in
prose. Do not add a footer where the file has none. When asked for a file, put it
in the preview panel and match the browser tab to its title.

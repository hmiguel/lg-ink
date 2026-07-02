# lg-ink

Displays monthly LG AC electricity cost, broken down per room, on a Pimoroni Inky e-ink display. Pulls usage data from the LG ThinQ Connect API.

## Local development (no hardware required)

```bash
python -m venv .venv
.venv/Scripts/activate      # Windows
source .venv/bin/activate   # macOS/Linux

pip install -r requirements.txt -r requirements-dev.txt
pytest
```

Rendering can be tested without any Inky hardware — `lg_ac_ink.renderer.render()` just returns a `PIL.Image`, and `lg_ac_ink.pipeline.generate_image()` builds one from cached data in `data/latest_summary.json`.

## Configuration

Copy `.env.example` to `.env` and fill in:

- `THINQ_PAT` — Personal Access Token from https://connect-pat.lgthinq.com
- `THINQ_CLIENT_ID` — any UUID4 you generate once and keep stable across runs (e.g. `python -c "import uuid; print(uuid.uuid4())"`)
- `THINQ_COUNTRY_CODE` — defaults to `PT`
- `THINQ_BASE_URL` — only needed if LG changes the API host; defaults to `https://api-eic.lgthinq.com`

If `THINQ_PAT` isn't set, `lg_ac_ink.client_factory.build_thinq_client()` falls back to `MockThinQClient` with fake data — useful for local design/rendering work without hitting the real API.

## Deploying to the Raspberry Pi / Inky display

If you've already set up Pimoroni's `inky` library and confirmed it works (e.g. ran one of their `examples/` scripts successfully), **reuse that same virtualenv** instead of creating a separate one — it already has `inky` and its hardware dependencies (SPI, GPIO, etc.) working, which is the fiddly part to get right.

```bash
source ~/.virtualenvs/pimoroni/bin/activate   # or wherever your working inky venv lives

pip install requests python-dotenv   # Pillow is normally already present via inky's own deps

cd ~
git clone https://github.com/hmiguel/lg-ink.git
cd lg-ink
cp .env.example .env
# edit .env with THINQ_PAT and THINQ_CLIENT_ID
```

Run it:

```bash
python -m lg_ac_ink
```

This fetches current + previous month costs for all AC devices, writes `data/latest_summary.json`, renders the display image, and pushes it to the panel via `inky.auto()`.

### Scheduling

Run it on a schedule with cron, e.g. daily at 7am:

```
0 7 * * * cd ~/lg-ink && /path/to/pimoroni/venv/bin/python -m lg_ac_ink >> ~/lg-ink/cron.log 2>&1
```

## Project layout

- `lg_ac_ink/thinq_client.py` — `ThinQClient` interface + `MockThinQClient`
- `lg_ac_ink/real_thinq_client.py` — real LG ThinQ Connect API client
- `lg_ac_ink/cost.py` — monthly cost calculation (current + previous month)
- `lg_ac_ink/renderer.py` — renders a `MonthlyCostSummary` to a `PIL.Image`
- `lg_ac_ink/inky_display.py` — pushes an image to the physical Inky display
- `lg_ac_ink/pipeline.py` — wires retrieval → JSON cache → render → display together
- `lg_ac_ink/i18n.py` — EN/PT translations (set active language in `lg_ac_ink/config.py`)
- `scripts/debug_thinq.py` — standalone script to sanity-check the real API connection

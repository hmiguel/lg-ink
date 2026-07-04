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

Developed and tested on a **Raspberry Pi Zero 2 W** running Raspberry Pi OS (Bookworm) with a Pimoroni **Inky Impression**. Other Pi models and Inky displays will likely work too (`inky.auto()` detects the panel automatically), but the button GPIO pins and `lgpio` build steps below assume this hardware.

```bash
cd ~
git clone https://github.com/hmiguel/lg-ink.git
cd lg-ink
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt -r requirements-inky.txt
cp .env.example .env
# edit .env with THINQ_PAT and THINQ_CLIENT_ID
```

Run it:

```bash
.venv/bin/python -m lg_ac_ink
```

This fetches current + previous month costs for all AC devices, writes `data/latest_summary.json`, renders the display image, and pushes it to the panel via `inky.auto()`.

### Scheduling

Run it on a schedule with cron, e.g. daily at 7am:

```
0 7 * * * cd ~/lg-ink && ~/lg-ink/.venv/bin/python -m lg_ac_ink >> ~/lg-ink/cron.log 2>&1
```

Edit with `crontab -e`, then confirm with `crontab -l`. Cron runs with a minimal environment, so use absolute paths for the venv's `python` binary.

### Buttons (Inky Impression)

The Inky Impression's 4 side buttons (A/B/C/D, BCM GPIO pins 5/6/16/24) are wired up in `scripts/buttons.py`:

- **A** — refresh now (re-fetch + re-render + push, same as a manual run)
- **B** — shut down the Pi
- **C/D** — unassigned

It's a long-running listener, so it needs `systemd` rather than `cron`:

`lgpio` builds a C extension, so install its build dependencies first:

```bash
sudo apt update
sudo apt install -y swig python3-dev liblgpio-dev
```

Then:

```bash
pip install -r requirements-inky.txt   # pulls in gpiozero + lgpio
sudo cp scripts/lg-ink-buttons.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now lg-ink-buttons
```

`lgpio` matters on Raspberry Pi OS Bookworm — without it, gpiozero falls back to its legacy sysfs (`/sys/class/gpio`) driver, which is broken on Bookworm's kernel and fails with `OSError: [Errno 22] Invalid argument`.

Button B calls `sudo shutdown -h now`, so the `inky` user needs passwordless sudo for that one command. Add via `sudo visudo`:

```
inky ALL=(ALL) NOPASSWD: /sbin/shutdown
```

(Run `which shutdown` first to confirm the exact path on your system.)

Check it's running with `sudo systemctl status lg-ink-buttons` or watch presses live with `journalctl -u lg-ink-buttons -f`.

## Project layout

- `lg_ac_ink/thinq_client.py` — `ThinQClient` interface + `MockThinQClient`
- `lg_ac_ink/real_thinq_client.py` — real LG ThinQ Connect API client
- `lg_ac_ink/cost.py` — monthly cost calculation (current + previous month)
- `lg_ac_ink/renderer.py` — renders a `MonthlyCostSummary` to a `PIL.Image`
- `lg_ac_ink/inky_display.py` — pushes an image to the physical Inky display
- `lg_ac_ink/pipeline.py` — wires retrieval → JSON cache → render → display together
- `lg_ac_ink/i18n.py` — EN/PT translations (set active language in `lg_ac_ink/config.py`)
- `scripts/debug_thinq.py` — standalone script to sanity-check the real API connection
- `scripts/buttons.py` — Inky Impression button listener (refresh / shutdown), run via systemd

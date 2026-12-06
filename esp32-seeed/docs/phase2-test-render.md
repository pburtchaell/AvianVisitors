# Phase 2: Theodore's engine on the BirdNET Pi — test render

Fri Nov 20, 2026. Test collage of the current day's detections, rendered on the
BirdNET-Go Pi itself with Theodore's engine copied verbatim. No engine file
was edited or rewritten.

## Result

- Test PNG: `frame-today.png` in this folder (1200x1600, RGB), and on the Pi
  at `/home/muse/birdnet-frame/frame-today.png`.
- 11 species from Fri Nov 20, 2026, all present with handwritten labels:
  House Finch 80, American Crow 70, Red-breasted Nuthatch 13,
  Red-bellied Woodpecker 9, Black-capped Chickadee 8, Dark-eyed Junco 4,
  Redpoll 3, Black-billed Magpie 2, Blue Jay 2, Downy Woodpecker 1,
  Northern Flicker 1. Counts drift slightly between runs because detections
  keep arriving; the 15:47 run had Finch 79 / Woodpecker 9.
- Three consecutive renders all succeeded: 9.2s, 9.1s, 9.4s wall time.
- Per-run layout differs (pose is random per session in apt.js: House Finch
  was perched in run 1, in flight in run 3). That is the engine's own
  behaviour, not a bug.

## What was copied (verbatim)

Repo: https://github.com/Twarner491/AvianVisitors, branch `avian-visitors`,
commit `5950f807b29157fde671ce302788d3f676d4ccca` (2026-10-22, "Merge pull
request #101"). License CC BY-NC-SA 4.0, personal non-commercial home use.

- On the Pi: `/home/muse/avian-visitors/` (depth-1 clone, 1.4 GB, 1478 files).
  `git status` there shows only two untracked added files (below); every
  tracked file is byte-identical to the upstream commit.
- On the VM (for the future repo): `upstream/` in this folder, same commit.

## What was installed on the Pi (user space only, no sudo, no system changes)

In `/home/muse/birdnet-frame/`:
- `.venv/` — Python 3.13 venv (created `--without-pip`; pip 26.3 installed
  via get-pip.py), with `playwright==1.62.0` and `Pillow 11.3.0`
  (exactly `frame/requirements-shoot.txt`).
- `~/.cache/ms-playwright/` — Chromium 151.0.7922.34 + headless shell
  (984 MB), via `playwright install chromium`.
- `syslibs/` — the 7 Chromium shared libraries DietPi does not ship,
  extracted from Debian trixie .debs with `dpkg-deb -x` (no install, no
  sudo): libnspr4, libnss3, libatk1.0-0t64, libatk-bridge2.0-0t64,
  libatspi2.0-0t64, libxcomposite1, libxdamage1. Their deps (glib, sqlite,
  xfixes) were already installed. Chromium is launched with
  `LD_LIBRARY_PATH=/home/muse/birdnet-frame/syslibs/usr/lib/aarch64-linux-gnu`.
  Without this, `chrome` fails with `libnspr4.so: cannot open shared
  object file`. `playwright install-deps` (sudo apt) was NOT used.
- Nothing was written to `/opt/birdnet-go`. BirdNET-Go service, config and
  database were only read (API + a read of the daily endpoint).

## The shim (my code, outside the engine)

`render_today.py` (in this folder and on the Pi at
`/home/muse/birdnet-frame/render_today.py`, md5-identical) does three things:

1. Fetches today's species from BirdNET-Go's v2 API at
   `http://localhost:80/api/v2/analytics/species/daily` — note port **80**,
   not 8080 as an earlier note said. The API is unauthenticated on the LAN.
   MQTT stays disabled.
2. Calls Theodore's own `shoot_birdweather()` from
   `~/avian-visitors/frame/shoot.py` verbatim. That function serves the
   bundled frontend on localhost, feeds it the species list via shoot.py's
   own API route handler, and routes cutouts to the local clone first.
   No BirdNET-Pi site is needed; this is the engine's built-in local mode.
3. Passes mic-frame look explicitly (`count_exp=0.4`, headline 42 px,
   eyebrow 18 px, `bird_names=True`, 600x800 viewport at dsf 2 = 1200x1600,
   `window_hours=24`, 180 s timeout) so the output matches Theodore's mic
   frame, not shoot_birdweather's BirdWeather defaults (`count_exp=1.0`).

Black-billed Magpie is not in Theodore's 333-species set, but it was heard
twice today, so the shim also covers it without touching the engine:
- Our generated Magpie illustrations were copied into the clone as new
  files only: `avian/assets/illustrations/pica-hudsonia.png` and
  `pica-hudsonia-2.png` (md5-verified against the VM cutouts). This is the
  mechanism shoot.py's own docstring describes for generated cutouts.
- `tables/dims.json` + `tables/masks.json` on the Pi are the repo tables
  plus the two Magpie entries, built by the repo's own
  `avian/scripts/build_masks.py --add pica-hudsonia pica-hudsonia-2`
  (lock/state paths redirected into the project folder via env vars).
  They are passed to shoot() as `dims_path`/`masks_path`, which is an
  explicit shoot() parameter. Tables now have 668 entries (666 + 2).
  A species with no mask entry is dropped by apt.js, so this was required
  for the Magpie to appear at all. It does appear, top right in run 1.

## Measurements (render 3, Fri Nov 20, 15:50 MST, nice -n 10)

- Wall time 9.4 s (runs 1-3: 9.2 / 9.1 / 9.4 s).
- Available RAM fell from ~1385 MB to a minimum of 1020 MB during the
  render, so the render (Chromium + Python) peaked at roughly 365 MB.
  Over 1 GB stayed free throughout; no OOM risk at this size.
- 1-minute load 0.74 to 0.96 on 4 cores during the render.
- BirdNET-Go detection was unaffected: process pid 694 stayed at 38.0%
  CPU / 22.5% MEM for the whole run, and House Finch detections were
  recorded at 15:49:09, 15:49:30 and 15:49:43, during and around render 2.

## Serving (test only, not yet persistent)

A plain static server is running on the Pi for testing:
`python -m http.server 8000` in `/home/muse/birdnet-frame/`,
listening on 0.0.0.0:8000. Verified:
`http://<birdnet-pi-ip>:8000/frame-today.png` returns 200 (451,632 bytes).
LAN-only; no port forwarding. It is started by hand (setsid/nohup) and
does NOT survive a reboot. A systemd unit or timer is a later step.

## Re-run a render

On the Pi, as user `muse`:
```
cd ~/birdnet-frame && nice -n 10 ./.venv/bin/python render_today.py
```
Output: `~/birdnet-frame/frame-today.png`. Logs: `render-today-1/2/3.log`.

## Caveats and open items

- The Pi's `muse` account appears to have passwordless sudo (`sudo -n true`
  exits 0), but no sudo was used anywhere in this phase, per the brief.
- `homelab-scp` does not work to or from this Pi: the Pi has no
  `/usr/lib/sftp-server`. Files were moved with `cat file | homelab-ssh …
  'cat > path'` (upload) and `homelab-ssh … 'cat path' > file` (download),
  md5-verified both ways.
- The VM `upstream/` clone took ~10 minutes (1.4 GB, model files included).
- The Tundra Swan cutout smudge fix is separate work by another agent and
  was not part of this phase; the Magpie cutouts used here looked clean.
- Not yet done (per scope call, secondary): systemd timer for 15-minute
  renders, persistent serving, production ESPHome firmware with WiFi
  (needs WiFi credentials from Patrick), Mom's second frame.

## Addendum: last24 default, 80% confidence, persistent serving (Sat Nov 21, 2026)

Items 1, 2 and 5 from Patrick's list, all on the Pi, no engine file touched.

- `render_today.py` rewritten (VM copy md5-identical to the Pi,
  `a28581658d63492c63b67b1fe5f09c3e`). Default mode is now `last24`
  (was `today`); `--mode today` still available. Counts now come from
  `/api/v2/detections?date=...&limit=1000&offset=...` (paged), filtered by
  timestamp window and confidence >= 0.80 (`--min-confidence`, default
  0.80). The daily analytics endpoint could not do this: it returns only
  aggregate `hourly_counts` plus a per-species `max_confidence`, no
  per-detection confidence. (`minConfidence` as an API query param is
  ignored by BirdNET-Go; filtering is client-side.) No DB read was needed.
- Threshold effect, measured Nov 21: last24 ending 05:00 goes from 15
  species / 246 detections to 13 / 79 (Canada Goose and Blue Jay drop
  out; Finch 102 -> 40, Crow 87 -> 11). Common Loon's one detection was
  >= 0.80, so it still appears. Verified with
  `render_today.py --mode last24 --as-of "2026-11-21 05:00"`, 9.8 s,
  1200x1600 RGB.
- Persistent serving: `/etc/systemd/system/birdnet-frame-serve.service`
  (http.server 8000, `Restart=always`),
  `birdnet-frame-render.service` (oneshot, `Nice=10`, output appended to
  `~/birdnet-frame/render.log`) and `birdnet-frame-render.timer`
  (`OnCalendar=*:0/15`, `Persistent=true`), all enabled. The hand-started
  http.server (pid 83116) was stopped. System units, not user units:
  the Pi's user systemd is broken (`loginctl show-user` fails with a
  dbus/login1 error, no user bus in SSH sessions), so sudo was used only
  to install the unit files; both services run as user `muse`.
- Verification Nov 21, 13:41 MST: manual `systemctl start
  birdnet-frame-render.service` exited 0, fresh render 12.2 s, last24
  ending 13:41, 14 species (Finch 18, Crow 13 on top), frame-today.png
  436,878 bytes, 1200x1600 RGB; `curl
  http://<birdnet-pi-ip>:8000/frame-today.png` 200, same byte count.
  Timer fire at 13:45 confirmed by a second render.log entry and a
  newer PNG mtime.
- URL and filename unchanged: the firmware still fetches
  `http://<birdnet-pi-ip>:8000/frame-today.png`.

# AvianVisitors

## ESP32 version

This is a fork of Teddy Warner's Avian Visitors project. Upstream is [Twarner491/AvianVisitors](https://github.com/Twarner491/AvianVisitors). All credit for the collage, the illustrations and the BirdNET-Pi overlay goes to Teddy and the upstream contributors, and to the BirdNET-Pi project it builds on. Thanks!

This fork adds two things: an ESP32 build that shows the collage on a small board instead of a Pi-driven frame, and eight bird illustrations the upstream set does not have. Upstream engine files are untouched. The only upstream files changed are the ones that carry the new birds: the 16 illustrations in `avian/assets/illustrations/`, `avian/frontend/dims.json` and `masks.json`, the version bumps in `avian/frontend/apt.js`, and this README, plus `.gitignore` for the ESP32 build.

### How it works

The work is split in two. A Raspberry Pi renders the collage. The ESP32 board only fetches it and paints it.

- The Pi runs BirdNET-Go and renders the collage with the Avian Visitors engine itself, once every 15 minutes, then serves one PNG over the local network.
- The ESP32 board, a Seeed XIAO ePaper Display Board EE02 driving a 13.3in Spectra 6 panel, wakes once a day at 05:00, downloads the PNG, paints the panel and deep sleeps.
- The Pi does the heavy work because the render needs headless Chromium and around 365 MB RAM. The board has 8 MB PSRAM and no room for that. The split keeps the frame cheap and low power while the render stays full quality.

Everything for the ESP32 build lives in `esp32-seeed/`: ESPHome firmware for the board, the Pi render script and systemd units, cutout tools and docs. The eight new bird illustrations live with the other illustrations in `avian/assets/illustrations/`, as the Colorado Front Range bundle, `colorado-front-range-woodblock`, see `avian/bundles/colorado-front-range-woodblock/`. To deploy the build, point an agent at `AGENTS.md` at the repo root, then `esp32-seeed/DEPLOY.md`.

### Adding a new bird illustration

1. Generate the bird in kacho-e style, one perched and one in flight, on a plain background.
2. Cut it out to a transparent PNG with the tools in `esp32-seeed/tools/`.
3. Put the cutouts in `avian/assets/illustrations/`, named `<scientific>.png` (perched) and `<scientific>-2.png` (flight), and run the engine's own `build_masks.py --add <slugs>`. It adds the species to the dims and masks tables the renderer packs from.
4. Copy the illustrations and the updated tables to the Pi. The next render picks the new bird up.

Run the heavy steps on a beefier machine, a Mac mini or a Pi 4B, not a Pi 3A+. The cutout model and the Chromium render both want RAM the small boards do not have.

---

## BOM

| Qty | Description | Price | Link | Notes |
|-----|-------------|-------|------| ----- |
| 1 | Raspberry Pi (4B / 5 / 3A+ / Zero 2W) | ~$25-80 | [Amazon](https://amzn.to/43yLDZJ) | [See note for 512 MB Pis](https://github.com/mcguirepr89/BirdNET-Pi/wiki/RPi0W2-Installation-Guide) |
| 1 | Micro SD Card (≥32 GB) | ~$10 | [Amazon](https://amzn.to/4eGy7te) | |
| 1 | USB lavalier microphone | $16.95 | [Amazon](https://amzn.to/4vLSaMK) | |
| 1 | Pi power supply | ~$10 | - | |

Optional: a [Gemini API key](https://aistudio.google.com/apikey) to restyle illustrations, an [eBird API key](https://ebird.org/api/keygen) to filter species by region.

### Kits

I offer the bird mic and the wall frame as separate electronics kits. I put up a store for some of my open-source projects and will soon be able to offer kits cheaper than buying all the components individually, once I start buying in bulk.

- [Bird mic kit](https://theodore.net/store/avian-mic/)
- [Frame kit](https://theodore.net/store/avian-visitors/)

---

## 1. Flash the SD card

Use [Raspberry Pi Imager](https://www.raspberrypi.com/software/). Pick Raspberry Pi OS Lite (64-bit). In the customisation dialog set:

- Username
- WiFi SSID + password
- Hostname: `birdnet`
- Enable SSH with password auth

Plug the USB mic into the Pi. Place the capsule in a window or mount it outside. Boot.

---

## 2. Run the installer

Installer assumes passwordless sudo (Raspberry Pi OS Lite default - if you've tightened it, run `sudo raspi-config` -> *System Options* -> restore the default first).

```bash
ssh <your-username>@birdnet.local
curl -s https://raw.githubusercontent.com/Twarner491/AvianVisitors/avian-visitors/newinstaller.sh | bash
```

Clones this fork, installs BirdNET-Pi, symlinks the AvianVisitors overlay into the Caddy web root. Takes 20-40 minutes. Reboots when done.

Collage: `http://birdnet.local/`. Stock BirdNET-Pi UI: `http://birdnet.local/index.php`. The menu button in the top right opens an admin overlay with Settings, System, Logs, and Tools.

Stock BirdNET-Pi pages still render, but privileged legacy controls are not enabled. Use the Avian Visitors menu for the station controls it exposes, and SSH for remaining maintenance.

Optional Google Drive backups are set up under **Settings → Nightly Drive backup**. Local cleanup stays unavailable until an archive run has been verified.

### Local admin access

Optional password protection for local administrator controls can be enabled in **Settings**. Public bird pages remain available without signing in, while live audio is unavailable when protection is on.

If no password is configured, or the state is missing or invalid, recover it from an SSH session:

```bash
sudo /usr/local/sbin/avian-admin-control password-reset
```

The command prompts privately for a new password. Return to **Settings** after it finishes.

### Correcting a detection

Open a bird's postcard, expand a clip under **Recordings**, and choose
**Mark incorrect**. This requires station admin access and removes only that
detection from the database and counts. Audio and spectrogram files stay on disk.
Shared listening-period links are read-only.

If another detection arrives while you review a clip, the list may refresh
before you can confirm. Custom WAL databases need Educators insertion tracking
for this control; otherwise it stays hidden.

### Educators mode

Educators mode is an optional profile for the BirdNET-Pi website. It adds a fifth menu page for starting, pausing, organizing, and reviewing listening periods. Enable it after installation over SSH:

```bash
sudo /usr/local/sbin/avian-educators enable
```

New stations can also install with the profile enabled:

```bash
curl -fsSL https://raw.githubusercontent.com/Twarner491/AvianVisitors/avian-visitors/newinstaller.sh | bash -s -- --educators
```

Listening periods scope the Collage, Stats, Atlas, and available detection clips without copying or protecting audio files from normal retention. Saved period and folder exports require a direct local connection. See [the Educators guide](docs/educators.md) for the full workflow and privacy details.

### Updating an existing station

For the first v1 update, or if an interrupted older update left the admin helper missing and Tools locked, keep the existing checkout and run this verified setup over SSH:

```bash
upgrade=$(mktemp "$HOME/avian-v1-upgrade.XXXXXX")
curl -fsSL https://raw.githubusercontent.com/Twarner491/AvianVisitors/avian-visitors/scripts/bootstrap_v1.sh -o "$upgrade"
sudo bash "$upgrade"
rm -f "$upgrade"
```

After v1, use **Tools → Pull latest** or run:

```bash
cd ~/BirdNET-Pi
./scripts/update_birdnet.sh
```

The updater preserves custom bird artwork, generated mask data, and existing credentials. It stops if other tracked files have local edits. It verifies and stages one official release before changing the checkout. If applying that release is interrupted, keep the new checkout and resume the same prepared installation without fetching another release:

```bash
sudo /usr/local/sbin/avian-service-refresh
```

If the installed refresher itself is missing or unsafe, use the verified setup command above. An already-running older updater cannot gain the new preparation checks until it has finished or been recovered this way. Only use `sudo /usr/local/sbin/avian-admin-control password-reset` for missing credentials after the helper is installed successfully.

---

## 3. Illustration bundles

By default, new stations use the included Japanese Woodblock bundle, which covers Western North America. If you live elsewhere or want a different style, open **Settings → Bird bundle** or browse available bundles at [avianvisitors.com/bundles](https://avianvisitors.com/bundles). On the public site, **Use on my local station** is the main action. Its adjacent command button opens and copies one line. After SSHing into a station or BirdFrame, run:

```bash
sudo avian-bundle use '<BUNDLE_ID>'
```

With a saved location, the device downloads the bundle's birds expected there throughout the year. Coordinates are not sent to the bundle catalog. Without a location, it downloads the full set; add `--all-species` to request the full set explicitly. In Settings, **Refresh local birds** reapplies a changed location to the current downloaded bundle.

To share your own set, open **Tools → Your data → Export bundle**. Review the local illustrations, download the upload-ready ZIP, then sign in at [avianvisitors.com/bundles](https://avianvisitors.com/bundles) and upload it. The station never uploads a bundle automatically.

### Restyle or generate your own

The repo includes 666 illustrations for 333 species, each perched and in flight. To restyle them or generate a set for your own region:

```bash
pip install -r ~/BirdNET-Pi/avian/scripts/requirements.txt
export GEMINI_API_KEY='your-key'  # image generation requires billing enabled

# generate on a cream ground, cut the ground off, rebuild the collage masks
python3 ~/BirdNET-Pi/avian/scripts/pregen.py --labels ~/BirdNET-Pi/model/labels.txt --force
python3 ~/BirdNET-Pi/avian/scripts/cutout.py
python3 ~/BirdNET-Pi/avian/scripts/build_masks.py
```

On an installed station, run all three commands in order. The first changed
PNG temporarily marks the included artwork unavailable; the final
`build_masks.py` call atomically republishes matching geometry and restores it.
Do not copy individual PNGs directly into the live illustration directory.

If `cutout.py` runs out of memory, retry with `--model u2net`. The default model has been [OOM-killed even on an 8 GB Pi 5](https://github.com/Twarner491/AvianVisitors/pull/89); on a Pi with 4 GB or less, start with `--model u2net`.

Filter to your region with `--ebird-region US-CA` (needs `EBIRD_API_KEY`). The full pipeline, prompt, reference images, and per-species tuning live in [`avian/scripts/README.md`](avian/scripts/README.md). Style lives in [`prompt.template.md`](avian/scripts/prompt.template.md).

---

## 4. (Optional) Forward off your LAN

See [`avian/forwarding/`](avian/forwarding/) for three independent recipes:

- **Cloudflare Tunnel** for a public HTTPS URL.
- **Home Assistant REST sensor** that exposes the latest detection.
- **MQTT bridge** that publishes every new detection.

---

## Repo layout

```
avian/                  # everything we add to BirdNET-Pi
├── frontend/           # static HTML/JS/CSS for the collage
├── assets/             # 666 bundled illustrations + photo-cutout fallbacks
├── api/                # PHP shims served by BirdNET-Pi's PHP-FPM
├── scripts/            # generate -> cutout -> masks pipeline + prompt
└── forwarding/         # optional HA / MQTT / Cloudflare configs
frame/                  # optional e-ink wall display
```

Avian Visitors also maintains the root-level installer, security, test, and
release-documentation files used to ship those two trees. Other inherited
application files remain upstream BirdNET-Pi unless a release note says
otherwise.

---

## Wall frame

An optional e-ink frame puts the bird collage on a panel by your window. Build it from [`frame/`](frame/README.md). It can run off your own BirdNET mic, from BirdWeather around a ZIP code, or from one public BirdWeather station with `frame/install.sh --station-id <ID>`.

---

## License

CC-BY-NC-SA-4.0, inherited from [BirdNET-Pi](https://github.com/Nachtzuster/BirdNET-Pi/blob/main/LICENSE). Non-commercial use only. See the [BirdNET-Pi README](https://github.com/Nachtzuster/BirdNET-Pi/blob/main/README.md) for full Cornell attribution.

---

- [Fork this repository](https://github.com/Twarner491/AvianVisitors/fork)
- [Watch this repo](https://github.com/Twarner491/AvianVisitors/subscription)
- [Create issue](https://github.com/Twarner491/AvianVisitors/issues/new)

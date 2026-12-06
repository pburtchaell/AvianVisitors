# Avian Visitors on ESP32

An ESP32 version of Avian Visitors. A Raspberry Pi renders the collage. A Seeed 13.3in e-ink panel shows it. The board fetches one PNG over WiFi once a day and sleeps the rest of the time.

## Architecture

- BirdNET-Go on a Raspberry Pi records detections.
- `pi/render_today.py` on the Pi reads the last 24 hours from the BirdNET-Go v2 API, keeps detections at 80% confidence or better, takes the top 9 species and renders the collage with the Avian Visitors engine itself in headless Chromium. A systemd timer re-renders every 15 minutes. A service serves the PNG on port 8000.
- The EE02 board wakes at 05:00, fetches `frame-today.png` over WiFi, paints the Spectra 6 panel and deep sleeps until the next 05:00.
- The Pi does the heavy work. The ESP32 only downloads and paints. That split is the whole point: the board has 8 MB PSRAM and no room for a browser or a render pipeline.

## Hardware

- Seeed 13.3in Spectra 6 e-ink display, 1200x1600, SKU 100088646
- Seeed XIAO ePaper Display Board EE02, SKU 100067144, with XIAO ESP32-S3 Plus and 8 MB PSRAM
- A Raspberry Pi 4B running BirdNET-Go, or any machine that can run BirdNET-Go and the render script

Do not run the render on a Pi 3A+. The render runs headless Chromium and peaks around 365 MB RAM. It runs fine on a Pi 4B. On a 3A+ it is slow and tight, so run the render on a beefier machine and let the small board just fetch the PNG.

## Setup

1. On the Pi, copy `pi/render_today.py`, `pi/frame-config.yaml` and `pi/shoot.py.patch` next to your Avian Visitors checkout. Apply the patch to `frame/shoot.py` for the label tunables. Install the systemd units in `pi/systemd/` and enable the timer and the serve service.
2. Create `secrets.yaml` next to the firmware with your WiFi SSID and password, the Home Assistant API encryption key and the OTA password. Never commit it. See `firmware/secrets.yaml.example`.
3. Flash `firmware/birdnet-frame-test.yaml` first. It draws a test pattern once on boot, no WiFi. If the six colour bars and BIRDNET TEST show, the panel and pins work.
4. Set your Pi IP in `firmware/birdnet-frame.yaml`, set `mode: deployed`, compile with `esphome compile` and flash over USB. `esphome upload` alone does not compile, so always compile first.
5. The board wakes at 05:00, fetches the PNG, paints and sleeps. For updates, flip to test mode first: in deployed mode the board is asleep and OTA only works during the brief 05:00 wake.

The board and the Pi must reach each other on your LAN. The Pi serves port 8000, so allow it from the board's subnet if your Pi runs a firewall. If the board is on an isolated IoT VLAN and the Pi is on your main LAN, the fetch fails at TCP connect.

## Adding a new bird illustration

1. Generate the bird in kacho-e style, one perched and one in flight, on a plain background. See `images/generated/` for the eight species added here.
2. Cut out the bird to a transparent PNG. `tools/cutout-one.py` does one image, `tools/cutout-model.py` does a batch. Clean edges with `tools/sanitize-cutout.py`.
3. Copy the cutouts into the illustrations folder and run the engine's own `build_masks.py --add`. It adds the species to the dims and masks tables the renderer packs from.
4. Copy the updated tables to the Pi. The next timer render picks the new bird up.
5. Run the heavy steps on a beefier machine, a Mac mini or a Pi 4B, not a Pi 3A+. The cutout model and the Chromium render both want RAM the small boards do not have.

## New birds in this fork

Eight species not in the upstream 333, generated in kacho-e style with perched and flight poses each: Black-billed Magpie, Tundra Swan, Cassin's Finch, Snow Goose, Northern Shrike, Mississippi Kite, Pinyon Jay, Cackling Goose. Originals in `images/generated/`, transparent cutouts in `images/cutouts/`.

## Files

- `firmware/` - ESPHome YAMLs for the EE02 board, test and production. No binaries: ESPHome bakes your WiFi password and keys into the compiled binary, so build it yourself.
- `pi/` - render script, config, shoot.py patch, systemd units, test render scripts
- `tools/` - cutout scripts
- `docs/` - gap analysis, phase 2 render write-up, species list, ESPHome logs
- `images/` - new bird illustrations and cutouts
- `frame-today.png` - example render from the live frame

## Status

Live since Nov 20, 2026. Render verified on a Pi 4B, three renders 9.1 to 9.4 seconds. Board verified end to end Nov 20 to 21: test pattern, WiFi fetch, full panel refresh, deep sleep to 05:00, Home Assistant adoption, OTA.

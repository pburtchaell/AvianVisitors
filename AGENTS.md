# AGENTS.md

Agent entry point for this fork of Avian Visitors. Read this file first, then the file it points to for the job you were given. Do not guess at hardware, paths, or secrets.

## What this repo is

A fork of Teddy Warner's Avian Visitors project. Upstream is Twarner491/AvianVisitors. All credit for the collage, the illustrations, and the BirdNET-Pi overlay goes to Teddy and the upstream contributors, and to the BirdNET-Pi project it builds on.

This fork adds an ESP32 build and eight bird illustrations the upstream set does not have. Upstream engine files are untouched. The only upstream files changed are the ones that carry the new birds: the 16 illustrations in `avian/assets/illustrations/`, `avian/frontend/dims.json` and `masks.json`, the version bumps in `avian/frontend/apt.js`, and the main README, plus `.gitignore` for the ESP32 build.

## Architecture, in one paragraph

A Raspberry Pi renders the collage. An ESP32 board only fetches it and paints it. BirdNET-Go on the Pi records detections. `render_today.py` on the Pi reads the last 24 hours from the BirdNET-Go v2 API, keeps detections at 80% confidence or better, takes the top 9 species, and renders with the Avian Visitors engine itself in headless Chromium. A systemd timer re-renders every 15 minutes and a service serves the PNG on port 8000. The Seeed EE02 board wakes at 05:00 America/Denver, fetches `frame-today.png` over WiFi, paints the 13.3in Spectra 6 panel, and deep sleeps. The Pi does the heavy work because the render needs headless Chromium and around 365 MB RAM. The board has 8 MB PSRAM.

## Layout

- `esp32-seeed/DEPLOY.md` — the deploy guide. Start here to deploy to a Pi and a Seeed ESP32.
- `esp32-seeed/pi/` — Raspberry Pi side. Render script, config, `shoot.py` patch, systemd units, test renders.
- `esp32-seeed/firmware/` — ESP32 side. ESPHome YAMLs for the EE02 board, test and production, plus `secrets.yaml.example`.
- `esp32-seeed/tools/` — cutout tools and the bird-move script.
- `esp32-seeed/docs/` — gap analysis, phase 2 render write-up, species list, ESPHome logs.
- `avian/assets/illustrations/` — all bird illustrations, upstream 666 plus the 8 new Colorado Front Range birds, named `<scientific>.png` (perched) and `<scientific>-2.png` (flight).
- `avian/frontend/dims.json`, `avian/frontend/masks.json` — geometry and silhouette tables the renderer packs from. Rebuild with `avian/scripts/build_masks.py` after changing the illustration set. Do not edit by hand.
- `avian/bundles/colorado-front-range-woodblock/` — the Colorado Front Range bundle: the 8 new birds, woodblock style, as a bundle manifest. See its README.

Do not put bird media in `esp32-seeed/`. Media lives with the other illustrations in `avian/assets/illustrations/`. The old `esp32-seeed/images/` folder was removed when the birds moved there.

## Deploy

Follow `esp32-seeed/DEPLOY.md` in order. Summary:

1. Pi: copy `esp32-seeed/pi/`, apply the `shoot.py` patch, install the systemd timer and serve service, verify a render and a `curl` of `frame-today.png`.
2. ESP32: copy `esp32-seeed/firmware/secrets.yaml.example` to `secrets.yaml` next to the firmware and fill it in. Never commit `secrets.yaml`. Flash the test YAML first, then the production YAML. Always run `esphome compile` before `esphome upload`, because upload alone does not compile.
3. Verify: board wakes at 05:00, fetches the PNG, paints, sleeps. Check the Pi render timer, the serve service, and the panel.

## Rules

- Never commit secrets. `secrets.yaml`, `.esphome/`, and `*.factory.bin` are gitignored. ESPHome bakes WiFi passwords and keys into the compiled binary, so never commit a binary.
- Never run the render on a Pi 3A+. Run heavy steps on a Pi 4B or a Mac mini. The cutout model and the Chromium render both want RAM the small boards do not have.
- Pi and board must reach each other on the LAN. If the board is on an isolated IoT VLAN and the Pi is on the main LAN, the fetch fails at TCP connect.
- Do not copy individual PNGs directly into the live illustration directory on a station. Add them in this repo, rebuild `dims.json` and `masks.json` with `build_masks.py`, then deploy the tables with the illustrations.
- Verify live before claiming done: a fresh render on the Pi, a 200 from port 8000, and a panel paint or a test-pattern flash on the board.

# Deploy Avian Visitors on a Pi and a Seeed ESP32

Point an agent at this file to deploy this fork. It assumes a fresh checkout of this repo, a Raspberry Pi running BirdNET-Go, and Seeed hardware on hand. Read `AGENTS.md` at the repo root first if you have not already.

## Hardware

- Raspberry Pi 4B running BirdNET-Go. Do not use a Pi 3A+ for the render.
- Seeed 13.3in Spectra 6 e-ink display, 1200x1600, SKU 100088646.
- Seeed XIAO ePaper Display Board EE02, SKU 100067144, with XIAO ESP32-S3 Plus and 8 MB PSRAM.
- ESPHome 2026.11.0.

## Part 1: Pi, render and serve

1. On the Pi, copy `esp32-seeed/pi/render_today.py`, `esp32-seeed/pi/frame-config.yaml`, and `esp32-seeed/pi/shoot.py.patch` next to your Avian Visitors checkout.
2. Apply the patch to `frame/shoot.py` for the label tunables. The patch is in `esp32-seeed/pi/shoot.py.patch`.
3. Install the systemd units in `esp32-seeed/pi/systemd/` and enable the timer and the serve service: `birdnet-frame-render.timer` re-renders every 15 minutes, `birdnet-frame-serve.service` serves the PNG on port 8000.
4. Verify live: run `render_today.py` once, confirm `frame-today.png` is 1200x1600, and `curl` it from another machine on the LAN. Expect a 200. The render takes about 9 seconds on a Pi 4B and peaks around 365 MB RAM.

The render reads the last 24 hours from the BirdNET-Go v2 API, keeps detections at 80% confidence or better, takes the top 9 species, and renders with the Avian Visitors engine itself in headless Chromium.

## Part 2: ESP32, firmware and flash

1. Create `secrets.yaml` next to the firmware, from `esp32-seeed/firmware/secrets.yaml.example`. Fill in WiFi SSID and password, the Home Assistant API encryption key, and the OTA password. Never commit it.
2. Set your Pi IP in `esp32-seeed/firmware/birdnet-frame.yaml`.
3. Flash `esp32-seeed/firmware/birdnet-frame-test.yaml` first over USB. It draws a test pattern once on boot, no WiFi. If the six colour bars and BIRDNET TEST show, the panel and pins work.
4. Set `mode: deployed`, run `esphome compile` and flash `esp32-seeed/firmware/birdnet-frame.yaml` over USB. Always compile first. `esphome upload` alone does not compile, so it can silently re-flash a stale build.
5. The board wakes at 05:00, fetches the PNG, paints, and sleeps. For updates, flip to test mode first. In deployed mode the board is asleep and OTA only works during the brief 05:00 wake.

## Part 3: verify end to end

- Pi timer fired and `frame-today.png` is fresh.
- `curl http://<pi-ip>:8000/frame-today.png` returns 200 from the LAN.
- Board wakes at 05:00, fetches, paints, and deep sleeps. The full refresh takes about 39 seconds.
- Home Assistant adoption needs the API encryption key from `secrets.yaml`, entered in the Home Assistant UI.

## Troubleshooting

- Board cannot reach the Pi: check they are on the same LAN or routable subnets. An isolated IoT VLAN with the Pi on the main LAN fails at TCP connect.
- Panel paints only partly, then the board sleeps: the sleep path must wait for the display refresh to finish. See the `is_processing()` guard in the firmware.
- OTA port closed: the board is asleep in deployed mode. Wake it physically or wait for 05:00, and flash over USB instead.
- Render slow or out of memory: you are on too small a Pi. Move the render to a Pi 4B or a Mac mini and let the board just fetch the PNG.

## Adding a new bird

1. Generate the bird in kacho-e style, one perched and one in flight, on a plain background.
2. Cut it out to a transparent PNG with the tools in `esp32-seeed/tools/`.
3. Put the cutouts in `avian/assets/illustrations/`, named `<scientific>.png` (perched) and `<scientific>-2.png` (flight). Media lives with the other illustrations, never in `esp32-seeed/`.
4. Run `avian/scripts/build_masks.py --add` to rebuild `avian/frontend/dims.json` and `masks.json`.
5. Deploy the illustrations and the updated tables to the Pi. The next timer render picks the new bird up.

Run the heavy steps on a Pi 4B or a Mac mini, not a Pi 3A+.

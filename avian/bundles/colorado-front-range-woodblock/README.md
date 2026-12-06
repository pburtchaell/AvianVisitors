# Colorado Front Range bundle

Eight birds of the Colorado Front Range, in the same Japanese woodblock style as the upstream Western North America set. An add-on to `official-western-us-woodblock`, not a replacement. Bundle ID: `colorado-front-range-woodblock`.

## Species

- Black-billed Magpie, *Pica hudsonia*
- Tundra Swan, *Cygnus columbianus*
- Cassin's Finch, *Haemorhous cassinii*
- Snow Goose, *Anser caerulescens*
- Northern Shrike, *Lanius borealis*
- Mississippi Kite, *Ictinia mississippiensis*
- Pinyon Jay, *Gymnorhinus cyanocephalus*
- Cackling Goose, *Branta hutchinsii*

Each has a perched and a flight pose. Illustrations live in `avian/assets/illustrations/`, named `<scientific>.png` (perched) and `<scientific>-2.png` (flight), with the other illustrations. Geometry and silhouettes live in `avian/frontend/dims.json` and `masks.json`, rebuilt with `avian/scripts/build_masks.py` after the illustrations are added.

## Use

In this fork the bundle is already in the repo: deploy the illustrations and the updated `dims.json` and `masks.json` to the Pi with the rest of Avian Visitors, and the next render picks the new birds up.

To share it as a catalog bundle, use the upstream workflow in the main README, section 3: open Tools, Your data, Export bundle, review the illustrations, download the upload-ready ZIP, then upload it at avianvisitors.com/bundles. The station never uploads a bundle automatically.

## Add a bird to this bundle

Generate it in kacho-e style, perched and flight, cut it out to a transparent PNG with the tools in `esp32-seeed/tools/`, add the cutouts to `avian/assets/illustrations/`, add the species to `manifest.json` in this folder, and rebuild the masks. Run the heavy steps on a Pi 4B or a Mac mini, not a Pi 3A+.

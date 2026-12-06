# Bird gap analysis, Fri Nov 20, 2026

Source CSV: BirdNET-Go detections, Jul 7 to Nov 20, 2026, 115 species, 38,996 detections.
Theodore set: Avian Visitors `avian-visitors` branch, `avian/assets/illustrations/`, 666 files, 333 species, perched plus flight pose each.

## Headline

- Illustrations cover 107 of 115 detected species.
- Missing 8 species, 2,562 detections combined. Each missing species needs 2 new images, perched and flight, in Theodore's kacho-e style, then a cutout.
- Cutouts are a separate gap: `avian/assets/cutouts/` has only 157 species. Of the 115 detected, only 61 have a cutout ready, so 54 covered species still need cutouts made from their existing illustrations.

## Missing from Theodore's illustrations (generate new)

Sorted by detection count.

| Common name | Scientific name | Count | Avg confidence |
| --- | --- | --- | --- |
| Black-billed Magpie | Pica hudsonia | 2048 | 78.0% |
| Tundra Swan | Cygnus columbianus | 487 | 53.5% |
| Cassin's Finch | Haemorhous cassinii | 16 | 80.8% |
| Snow Goose | Anser caerulescens | 7 | 82.9% |
| Northern Shrike | Lanius borealis | 1 | 78.0% |
| Mississippi Kite | Ictinia mississippiensis | 1 | 85.0% |
| Pinyon Jay | Gymnorhinus cyanocephalus | 1 | 72.0% |
| Cackling Goose | Branta hutchinsii | 1 | 73.0% |

Notes: Black-billed Magpie is the big one, 4th most detected overall. Tundra Swan at 53.5% average confidence is a likely false positive for a Denver yard, check before generating. The 1-detection species may also be misidentifications, but they are cheap to generate if wanted.

## Cutout gap (illustration exists, cutout missing)

54 species, sorted by count. These need BiRefNet ground stripping / cutout from the existing illustrations, no new generation.

Black-capped Chickadee (2145), Common Nighthawk (1344), Blue Jay (1034), Eastern Screech-Owl (747), Northern Flicker (704), Black-crowned Night Heron (214), Downy Woodpecker (102), Eastern Phoebe (90), Yellow-billed Cuckoo (83), Trumpeter Swan (72), Redpoll (67), Greater White-fronted Goose (58), Red-bellied Woodpecker (55), Common Loon (46), Cooper's Hawk (42), Northern Pintail (18), Mallard (17), Common Grackle (14), European Herring Gull (13), Chimney Swift (12), Red-tailed Hawk (12), Broad-tailed Hummingbird (10), American Kestrel (10), Ring-necked Pheasant (8), Gadwall (8), Broad-winged Hawk (8), Killdeer (6), Red-headed Woodpecker (5), Eastern Kingbird (4), Eastern Bluebird (4), Pine Grosbeak (4), Wild Turkey (4), Peregrine Falcon (4), Least Flycatcher (4), Solitary Sandpiper (2), Osprey (2), Gray Catbird (2), Greater Yellowlegs (1), Field Sparrow (1), Dickcissel (1), Virginia Rail (1), Common Poorwill (1), Great Crested Flycatcher (1), Ring-billed Gull (1), Sandhill Crane (1), Wood Duck (1), plus the 8 missing species above once their illustrations are generated.

## Method

Matched by scientific name slug, for example `pica-hudsonia`, between the CSV and the illustration filenames in the `avian-visitors` branch. Illustrations are paired as `<slug>.png` and `<slug>-2.png`, perched and flight.

## Correction, Sat Nov 21, 2026 (cutout wiring)

The "cutout gap" above was a misread. `avian/assets/cutouts/` (157 species, perched-only) is NOT read by the render path: `frame/shoot.py` serves images from `avian/assets/illustrations/`, and `avian/scripts/build_masks.py` builds masks from the illustrations' alpha channel. No code in `frame/`, `avian/frontend/apt.js` or `avian/scripts/` references `assets/cutouts/`.

Verified Nov 21 on the Pi clone (byte-identical to upstream commit 5950f807, only the Magpie + 7 generated files added): all 46 species listed in the cutout gap already have transparent RGBA illustrations (both poses) and real silhouette mask entries in `tables/dims.json` + `masks.json`. A batch check of all 92 files found sane opaque fractions (21-55%); only the transparent-pixel RGB hygiene varies (most carry the cream RGB ~233,214,176 in fully transparent pixels, a few are zeroed to 0,0,0). That is cosmetic only: Chromium respects alpha, so it never shows in the render, and the files are upstream-tracked, so they were left untouched.

The real gap was the 7 generated species (all except Magpie, wired in Phase 2): their cutouts existed on the VM but were not in the Pi clone and had no mask entries. Wired Nov 21 by copying the 14 VM cutouts into the clone's `avian/assets/illustrations/` (md5-verified) and running the engine's own `build_masks.py --add` with `--frontend /home/muse/birdnet-frame/tables`. Tables went from 668 to 682 entries; all 14 new masks have sane fill ratios (0.20-0.32). A test render (`test-cutouts.png`, on the Pi and in this folder) shows Tundra Swan, Snow Goose and Cassin's Finch alongside Chickadee, Blue Jay, Flicker and House Finch, all clean. No rembg runs were needed for the 46: their illustrations were already cutouts.

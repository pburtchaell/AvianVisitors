#!/usr/bin/env python3
"""MY SHIM (not Theodore's code): render the BirdNET-Go collage on the Pi.

Fetches species counts from BirdNET-Go's v2 API on localhost:80, then calls
Theodore's own shoot_birdweather() from ~/avian-visitors/frame/shoot.py
verbatim. shoot_birdweather serves the bundled frontend on localhost, feeds
it the species list, and routes cutouts to the local clone first. No engine
file is edited. Render tunables (headline, labels, bird size)
live in frame-config.yaml next to this script; shoot.py applies them at
capture time through its own _make_js_handler override pattern, so apt.js
stays byte-identical to upstream.

Mic-frame look (count_exp 0.4, bird names on) so the output matches
Theodore's mic frame, not the BirdWeather defaults (count_exp 1.0) that
shoot_birdweather would otherwise apply. Sizes come from the YAML.

Dims/masks come from ~/birdnet-frame/tables/ (repo tables plus the two
Black-billed Magpie entries built by the repo's own
avian/scripts/build_masks.py --add). The Chromium shared libraries
that Debian does not ship on this DietPi image live in
~/birdnet-frame/syslibs/ (plain .deb extractions, no system install).

COUNTS: from /api/v2/detections (paged, per calendar day), NOT from the
daily analytics endpoint. The daily endpoint returns only aggregate
hourly_counts plus a per-species max_confidence, so it cannot apply a
per-detection confidence filter. Only detections with confidence >=
MIN_CONFIDENCE (default 0.80, --min-confidence) count toward a species'
collage total; a species with no qualifying detection does not appear.
Verified Sat Nov 21, 2026: for the last24 window ending 05:00, the filter
drops 15 species / 246 detections to 14 / 79 (Canada Goose and Blue Jay
fall out; Snow Goose 3 -> 1, Magpie 3 -> 1). Common Loon's single
detection was >= 0.80, so the threshold does not remove every
suspicious species; it only removes low-confidence ones.

MODES:
  last24 - the previous 24 hours ending at the reference time (default).
           The deployed frame wakes at 05:00, when a calendar-day render
           would be nearly empty (only midnight-05:00); last24 is what
           the 05:00 pull renders. The Pi timer runs this every 15 min.
  today  - calendar-day counts.

  --as-of "YYYY-MM-DD HH:MM" sets the reference time instead of now, so the
  05:00 window can be simulated in the daytime and verified.
"""
import argparse
import json
import os
import sys
import time
import urllib.request
from datetime import datetime, timedelta

os.environ["LD_LIBRARY_PATH"] = (
    "/home/muse/birdnet-frame/syslibs/usr/lib/aarch64-linux-gnu:"
    + os.environ.get("LD_LIBRARY_PATH", "")
)

HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(HERE, "frame-config.yaml")

# Fallbacks if frame-config.yaml is missing; the file holds the live values.
DEFAULTS = {
    "headline_px": 34,
    "eyebrow_px": 18,
    "label_near": 1,
    "label_max_px": 17,
    "label_min_px": 11,
    "count_exp": 0.4,
    "bird_scale": 1.2,
    "label_bow": 0.06,
    "head_gap_scale": 1.0,
    "max_species": 9,
}


def load_config():
    """Flat `key: value` YAML only (no PyYAML on the Pi)."""
    cfg = {}
    try:
        with open(CONFIG_PATH) as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#") or ":" not in line:
                    continue
                key, _, val = line.partition(":")
                val = val.strip()
                try:
                    cfg[key.strip()] = float(val) if "." in val else int(val)
                except ValueError:
                    cfg[key.strip()] = val
    except FileNotFoundError:
        pass
    return cfg
CLONE = os.path.expanduser("~/avian-visitors")
sys.path.insert(0, os.path.join(CLONE, "frame"))

from shoot import shoot_birdweather  # noqa: E402  (verbatim engine code)

API_DETECTIONS = "http://localhost:80/api/v2/detections"
DEFAULT_MIN_CONFIDENCE = 0.80


def fetch_day(date_str):
    """All detections for one calendar date, paged (limit 1000/page)."""
    out, offset = [], 0
    while True:
        url = f"{API_DETECTIONS}?date={date_str}&limit=1000&offset={offset}"
        with urllib.request.urlopen(url, timeout=15) as resp:
            page = json.load(resp)
        out.extend(page["data"])
        if offset + len(page["data"]) >= page["total"]:
            return out
        offset += len(page["data"])


def counts_in_window(dets, lo, hi, min_confidence):
    """Count detections with timestamp in [lo, hi) and confidence >= threshold."""
    out = {}
    for d in dets:
        ts = datetime.fromisoformat(d["timestamp"])
        if ts < lo or ts >= hi:
            continue
        if d["confidence"] < min_confidence:
            continue
        sci = d["scientificName"]
        if sci in out:
            out[sci]["n"] += 1
        else:
            out[sci] = {"sci": sci, "com": d["commonName"], "n": 1}
    return sorted(out.values(), key=lambda s: -s["n"])


def today_species(ref, min_confidence):
    dets = fetch_day(ref.strftime("%Y-%m-%d"))
    lo = ref.replace(hour=0, minute=0, second=0, microsecond=0)
    hi = lo + timedelta(days=1)
    return counts_in_window(dets, lo, hi, min_confidence)


def last24_species(ref, min_confidence):
    lo = ref - timedelta(hours=24)
    dets = fetch_day((ref - timedelta(days=1)).strftime("%Y-%m-%d"))
    dets += fetch_day(ref.strftime("%Y-%m-%d"))
    return counts_in_window(dets, lo, ref, min_confidence)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["today", "last24"], default="last24")
    ap.add_argument("--as-of", default=None,
                    help='Reference time "YYYY-MM-DD HH:MM" (default: now). '
                         "Use it to simulate the 05:00 window in daytime.")
    ap.add_argument("--min-confidence", type=float,
                    default=DEFAULT_MIN_CONFIDENCE)
    ap.add_argument("--out", default=None)
    # Render tunables: None means "take it from frame-config.yaml".
    # An explicit flag beats the file.
    ap.add_argument("--label-near", type=int, default=None,
                    help="px of paper between silhouette and letters (upstream 2)")
    ap.add_argument("--label-max-px", type=int, default=None,
                    help="largest label type in px (upstream 21)")
    ap.add_argument("--label-min-px", type=int, default=None)
    ap.add_argument("--headline-px", type=int, default=None)
    ap.add_argument("--eyebrow-px", type=int, default=None)
    ap.add_argument("--count-exp", type=float, default=None)
    ap.add_argument("--bird-scale", type=float, default=None,
                    help="linear bird size scale (1.2 = 20% larger)")
    ap.add_argument("--label-bow", type=float, default=None,
                    help="max bow of a label run off its chord (upstream 0.06)")
    ap.add_argument("--head-gap-scale", type=float, default=None,
                    help="space between header text and collage (1.2 = 20% more)")
    ap.add_argument("--max-species", type=int, default=None,
                    help="most species on one collage (top N by count)")
    args = ap.parse_args()
    cfg = load_config()

    def setting(name, cli):
        if cli is not None:
            return cli
        return cfg.get(name, DEFAULTS[name])

    headline_px = setting("headline_px", args.headline_px)
    eyebrow_px = setting("eyebrow_px", args.eyebrow_px)
    label_near = setting("label_near", args.label_near)
    label_max_px = setting("label_max_px", args.label_max_px)
    label_min_px = setting("label_min_px", args.label_min_px)
    count_exp = setting("count_exp", args.count_exp)
    bird_scale = setting("bird_scale", args.bird_scale)
    label_bow = setting("label_bow", args.label_bow)
    head_gap_scale = setting("head_gap_scale", args.head_gap_scale)
    max_species = setting("max_species", args.max_species)
    if args.as_of:
        ref = datetime.strptime(args.as_of, "%Y-%m-%d %H:%M").astimezone()
    else:
        ref = datetime.now().astimezone()
    out = args.out or os.path.join(HERE, "frame-today.png")
    if args.mode == "last24":
        species = last24_species(ref, args.min_confidence)
        subtitle = "Heard in the Last 24 Hours"
        label = f"last24 ending {ref:%Y-%m-%d %H:%M} (conf >= {args.min_confidence:.2f})"
    else:
        species = today_species(ref, args.min_confidence)
        subtitle = "Heard Today"
        label = f"today {ref:%Y-%m-%d} (conf >= {args.min_confidence:.2f})"
    total_species = len(species)
    species = species[:int(max_species)]
    if total_species > len(species):
        print(f"capped to top {len(species)} of {total_species} species")
    print(f"{label}: {len(species)} species")
    for s in species:
        print(f"  {s['n']:>4}  {s['sci']}  ({s['com']})")
    start = time.monotonic()
    shoot_birdweather(
        out,
        species,
        title=subtitle,
        subtitle="Avian Visitors",
        timeout_ms=180000,
        dims_path=os.path.join(HERE, "tables", "dims.json"),
        masks_path=os.path.join(HERE, "tables", "masks.json"),
        count_exp=count_exp,
        headline_px=int(headline_px),
        eyebrow_px=int(eyebrow_px),
        bird_names=True,
        vw=600,
        vh=800,
        dsf=2,
        window_hours=24,
        label_near=int(label_near),
        label_max_px=int(label_max_px),
        label_min_px=int(label_min_px),
        bird_scale=float(bird_scale),
        label_bow=float(label_bow),
        head_gap_scale=float(head_gap_scale),
    )
    elapsed = time.monotonic() - start
    print(f"wrote {out} in {elapsed:.1f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

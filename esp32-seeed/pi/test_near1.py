"""Re-render the 7-species cutout wiring test with label_near=1, for a
before/after against test-cutouts.png (label_near 2)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "avian-visitors", "frame"))
from shoot import shoot_birdweather

HERE = os.path.dirname(os.path.abspath(__file__))
SPECIES = [
    {"sci": "Haemorhous mexicanus", "com": "House Finch", "n": 5},
    {"sci": "Poecile atricapillus", "com": "Black-capped Chickadee", "n": 4},
    {"sci": "Anser caerulescens", "com": "Snow Goose", "n": 3},
    {"sci": "Haemorhous cassinii", "com": "Cassin's Finch", "n": 2},
    {"sci": "Cyanocitta cristata", "com": "Blue Jay", "n": 2},
    {"sci": "Colaptes auratus", "com": "Northern Flicker", "n": 1},
    {"sci": "Cygnus columbianus", "com": "Tundra Swan", "n": 1},
]
shoot_birdweather(
    os.path.join(HERE, "test-fixed-2.png"),
    SPECIES,
    title="CUTOUT WIRING TEST",
    subtitle="Avian Visitors",
    timeout_ms=180000,
    dims_path=os.path.join(HERE, "tables", "dims.json"),
    masks_path=os.path.join(HERE, "tables", "masks.json"),
    count_exp=0.4,
    eyebrow_px=18,
    bird_names=True,
    vw=600,
    vh=800,
    dsf=2,
    label_near=1,
    label_max_px=17,
    headline_px=34,
    bird_scale=1.3,
    label_bow=0.03,
    head_gap_scale=1.2,
)
print("wrote test-cutouts-near1.png")

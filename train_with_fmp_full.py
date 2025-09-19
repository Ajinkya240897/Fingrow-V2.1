#!/usr/bin/env python3
# Placeholder trainer to satisfy Docker COPY step for Fingrow V2.1
# This ensures Docker build won't fail if full trainer is missing or times out.

import os, json

OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "app", "model")
os.makedirs(OUT_DIR, exist_ok=True)

with open(os.path.join(OUT_DIR, "model_stats.json"), "w") as f:
    json.dump({"note":"placeholder created during build V2.1"}, f)

print("Fingrow V2.1 placeholder trainer executed. model_stats.json written to", OUT_DIR)

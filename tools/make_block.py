"""Generate the system block diagram for the P1 project.

The circuit diagram answers "which pin connects to which". This answers "what
moves, and over what". The three tiers are drawn as columns so the single
crossing point - the gateway - is visually obvious, because the whole argument
of the project is that one board carries the other's data.

    python tools/make_block.py evidence
"""

import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
os.makedirs(OUT, exist_ok=True)

INK = "#1a1a1a"
MUTED = "#666666"
ACCENT = "#0b6b62"
EDGE = "#c2c2c2"
NODE_C = "#2b3a42"
GW_C = "#1d4d47"
CLOUD_C = "#3d6ea6"
SENSOR_C = "#3d7ea6"
RADIO = "#c2601c"

plt.rcParams["font.family"] = "DejaVu Sans"

fig, ax = plt.subplots(figsize=(14, 8.2), dpi=200)
ax.set_xlim(0, 14)
ax.set_ylim(0, 8.2)
ax.axis("off")

ax.text(0.3, 7.85, "System block diagram", fontsize=15, fontweight="bold",
        color=INK)
ax.text(0.3, 7.50, "Three tiers. Board 2 is the only device on both networks, "
                   "which is what lets Board 1 reach the cloud without joining it.",
        fontsize=10, color=MUTED)
ax.plot([0.3, 13.7], [7.30, 7.30], color=EDGE, linewidth=1.1)

# Tier bands, drawn first so everything else sits on top.
tiers = [(0.5, 4.0, "SENSING TIER", "no network credentials"),
         (5.1, 4.0, "EDGE TIER", "aggregates, buffers, controls"),
         (9.7, 3.8, "CLOUD TIER", "storage, dashboards, commands")]
for x, w, name, sub in tiers:
    ax.add_patch(FancyBboxPatch((x, 0.95), w, 5.95,
                                boxstyle="round,pad=0.03,rounding_size=0.08",
                                linewidth=1.0, edgecolor=EDGE,
                                facecolor="#fafafa", zorder=1))
    ax.text(x + w / 2, 6.62, name, ha="center", fontsize=10,
            fontweight="bold", color=ACCENT, zorder=2)
    ax.text(x + w / 2, 6.32, sub, ha="center", fontsize=8, color=MUTED,
            zorder=2)


def box(x, y, w, h, fill, title, lines, title_col="white", body_col="#d8e4e2"):
    ax.add_patch(FancyBboxPatch((x, y), w, h,
                                boxstyle="round,pad=0.03,rounding_size=0.07",
                                linewidth=1.2, edgecolor="#0d0d0d",
                                facecolor=fill, zorder=3))
    ax.text(x + w / 2, y + h - 0.34, title, ha="center", fontsize=10.5,
            fontweight="bold", color=title_col, zorder=4)
    for i, line in enumerate(lines):
        ax.text(x + w / 2, y + h - 0.72 - i * 0.30, line, ha="center",
                fontsize=8.2, color=body_col, zorder=4)


# --- Sensing tier ---------------------------------------------------------
box(0.85, 4.55, 3.3, 1.45, SENSOR_C, "DHT11", ["temperature, humidity",
                                               "1 Hz max sample rate"])
box(0.85, 1.55, 3.3, 2.45, NODE_C, "BOARD 1  -  node", [
    "ESP32, station mode",
    "never associates with an AP",
    "reads GPIO4 every 5 s",
    "builds a 26-byte packet",
    "seq + boot_id per packet",
])

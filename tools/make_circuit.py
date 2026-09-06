"""Generate the pin-level circuit diagram for the P1 project.

The report already carries an architecture block diagram and photographs. This
is the wiring itself: which pin connects to which, in the wire colours actually
used on the bench, so the build can be reproduced from the document alone.

    python tools/make_circuit.py evidence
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
EDGE = "#b8b8b8"
BOARD = "#2b2b2b"
SENSOR = "#3d7ea6"

W_GREEN = "#1f8a4c"
W_ORANGE = "#e07b28"
W_YELLOW = "#d4ad10"

plt.rcParams["font.family"] = "DejaVu Sans"

fig, ax = plt.subplots(figsize=(14, 8.6), dpi=200)
ax.set_xlim(0, 14)
ax.set_ylim(0, 8.6)
ax.axis("off")

ax.text(0.3, 8.25, "Circuit and wiring", fontsize=15,
        fontweight="bold", color=INK)
ax.text(0.3, 7.90, "Wiring is identical on both boards apart from the data pin. "
                   "No electrical connection exists between them.",
        fontsize=10, color=MUTED)
ax.plot([0.3, 13.7], [7.70, 7.70], color=EDGE, linewidth=1.1)


def esp32(x, y, label, data_pin, sublabel):
    """Draw a simplified DevKit showing only the three pins in use."""
    w, h = 2.5, 3.5
    ax.add_patch(FancyBboxPatch((x, y), w, h,
                                boxstyle="round,pad=0.03,rounding_size=0.08",
                                linewidth=1.4, edgecolor="#111111",
                                facecolor=BOARD, zorder=2))
    ax.text(x + w / 2, y + h - 0.32, "ESP32 DevKit", ha="center",
            fontsize=10.5, fontweight="bold", color="white", zorder=3)
    ax.text(x + w / 2, y + h - 0.60, "ESP32-D0WD-V3", ha="center",
            fontsize=7.5, color="#b9c6c4", zorder=3)
    ax.text(x + w / 2, y + 0.24, label, ha="center", fontsize=9,
            fontweight="bold", color="#7fd4c8", zorder=3)
    ax.text(x + w / 2, y - 0.16, sublabel, ha="center", fontsize=7.5,
            color=MUTED, zorder=3)


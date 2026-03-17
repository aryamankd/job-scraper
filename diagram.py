"""
Generates an architecture diagram for the Job Listings Scraper project.
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

fig, ax = plt.subplots(1, 1, figsize=(14, 7))
ax.set_xlim(0, 14)
ax.set_ylim(0, 7)
ax.axis("off")
fig.patch.set_facecolor("#0d1117")

# ── Colors ────────────────────────────────────────────────────────────────────
BG_DARK = "#161b22"
BORDER = "#30363d"
GREEN = "#3fb950"
BLUE = "#58a6ff"
PURPLE = "#bc8cff"
ORANGE = "#f0883e"
WHITE = "#e6edf3"
GRAY = "#8b949e"

def draw_box(x, y, w, h, label, sublabel=None, color=BLUE, fontsize=10):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.15",
        facecolor=BG_DARK,
        edgecolor=color,
        linewidth=1.5,
    )
    ax.add_patch(box)
    if sublabel:
        ax.text(x + w / 2, y + h / 2 + 0.15, label, ha="center", va="center",
                fontsize=fontsize, fontweight="bold", color=WHITE, family="monospace")
        ax.text(x + w / 2, y + h / 2 - 0.2, sublabel, ha="center", va="center",
                fontsize=7.5, color=GRAY, family="monospace")
    else:
        ax.text(x + w / 2, y + h / 2, label, ha="center", va="center",
                fontsize=fontsize, fontweight="bold", color=WHITE, family="monospace")

def draw_arrow(x1, y1, x2, y2, color=GRAY):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=1.5))

# ── Title ─────────────────────────────────────────────────────────────────────
ax.text(7, 6.6, "Job Listings Scraper — Architecture", ha="center", va="center",
        fontsize=16, fontweight="bold", color=WHITE, family="monospace")
ax.text(7, 6.25, "Tier 1: Free Public APIs  |  11 Companies  |  3 ATS Platforms",
        ha="center", va="center", fontsize=9, color=GRAY, family="monospace")

# ── Column 1: Data Sources (ATS APIs) ────────────────────────────────────────
ax.text(1.6, 5.6, "DATA SOURCES", ha="center", va="center",
        fontsize=8, fontweight="bold", color=ORANGE, family="monospace")

draw_box(0.3, 4.5, 2.6, 0.8, "Greenhouse API", "DoorDash, Databricks, Figma\nMongoDB, Brex, Airbnb, Okta, Unqork", color=GREEN)
draw_box(0.3, 3.2, 2.6, 0.8, "Ashby API", "Ramp", color=GREEN)
draw_box(0.3, 1.9, 2.6, 0.8, "SmartRecruiters API", "ServiceNow\nPalo Alto Networks", color=GREEN)

# ── Column 2: Scraper Core ───────────────────────────────────────────────────
ax.text(5.5, 5.6, "SCRAPER", ha="center", va="center",
        fontsize=8, fontweight="bold", color=ORANGE, family="monospace")

draw_box(4.1, 4.2, 2.8, 1.2, "Python Scraper", "requests + json\nPer-ATS fetcher functions\nNormalized schema", color=BLUE, fontsize=11)

# Arrows from sources to scraper
draw_arrow(2.9, 4.9, 4.1, 4.95, color=GREEN)
draw_arrow(2.9, 3.6, 4.1, 4.55, color=GREEN)
draw_arrow(2.9, 2.3, 4.1, 4.35, color=GREEN)

# ── Column 3: Filters ────────────────────────────────────────────────────────
ax.text(9.5, 5.6, "FILTERS", ha="center", va="center",
        fontsize=8, fontweight="bold", color=ORANGE, family="monospace")

draw_box(8.0, 4.6, 3.0, 0.7, "Keyword Match", "GTM, Strategy & Ops, BizOps\nRevOps, Monetization", color=PURPLE)
draw_box(8.0, 3.5, 3.0, 0.7, "Title Exclusion", "Accountant, M&A, Director\nVP, Sr Manager, FP&A", color=PURPLE)
draw_box(8.0, 2.4, 3.0, 0.7, "Location: USA Only", "State abbrevs, country code\nGreenhouseStr / SR country field", color=PURPLE)

# Arrow from scraper to filters
draw_arrow(6.9, 4.8, 8.0, 4.95, color=BLUE)
draw_arrow(6.9, 4.7, 8.0, 3.85, color=BLUE)
draw_arrow(6.9, 4.6, 8.0, 2.75, color=BLUE)

# ── Column 4: Output ─────────────────────────────────────────────────────────
ax.text(12.7, 5.6, "OUTPUT", ha="center", va="center",
        fontsize=8, fontweight="bold", color=ORANGE, family="monospace")

draw_box(11.8, 3.8, 1.8, 1.5, "listings.csv", "Company\nTitle\nLocation\nDepartment\nURL\nDate Posted", color=ORANGE)

# Arrows from filters to output
draw_arrow(11.0, 4.95, 11.8, 4.8, color=PURPLE)
draw_arrow(11.0, 3.85, 11.8, 4.4, color=PURPLE)
draw_arrow(11.0, 2.75, 11.8, 4.0, color=PURPLE)

# ── Footer stats ──────────────────────────────────────────────────────────────
stats = "11 companies  ·  3 ATS platforms  ·  0 API keys  ·  ~69 relevant US jobs"
ax.text(7, 0.7, stats, ha="center", va="center",
        fontsize=9, color=GRAY, family="monospace",
        bbox=dict(boxstyle="round,pad=0.4", facecolor=BG_DARK, edgecolor=BORDER, linewidth=1))

plt.tight_layout(pad=0.5)
plt.savefig("/Users/aryamankd/jobs/architecture.png", dpi=200, facecolor=fig.get_facecolor())
plt.close()
print("Saved → /Users/aryamankd/jobs/architecture.png")

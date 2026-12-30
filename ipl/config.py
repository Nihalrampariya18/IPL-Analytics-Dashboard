"""Central configuration: paths, palette and constants."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
VALIDATION_DIR = ROOT / "validation"
EXPORT_DIR = ROOT / "exports"

FIRST_SEASON, LAST_SEASON = 2008, 2019
APP_TITLE = "IPL Analytics"

# --- design tokens -------------------------------------------------------
BG = "#0B1120"
BG2 = "#111A2E"
CARD = "#172033"
CARD_HI = "#1E2A44"
BORDER = "#243049"
ORANGE = "#FF9F1C"
BLUE = "#38BDF8"
PURPLE = "#A78BFA"
GREEN = "#34D399"
RED = "#FB7185"
YELLOW = "#FACC15"
TEXT = "#F8FAFC"
MUTED = "#94A3B8"
DIM = "#64748B"
SEQ = [ORANGE, BLUE, PURPLE, GREEN, "#F472B6", YELLOW, RED, "#22D3EE"]

DATA_NOTE = (
    "Historical coverage: IPL seasons **2008-2019** (756 matches). The dataset holds match-level "
    "information only - there are **no batting, bowling or squad records**."
)

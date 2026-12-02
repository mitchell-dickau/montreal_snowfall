"""Config: Montréal November mean temperature from ECCC airport station data."""

# Location
LOCATION_NAME = "Montréal"

# Data: ECCC daily station observations
# Joined in order; on overlapping dates the later station wins.
#   7025250  MONTREAL/PIERRE ELLIOTT TRUDEAU INTL A   1941-09-01 → 2013-02-13
#   7025251  MONTREAL INTL A                          2013-02-14 → present
STATIONS = ["7025250", "7025251"]

# Analysis
MONTH = 11  # 1-12, or None for whole-year analysis
PERIOD_LABEL = "November"
PANELS = ["temperature"]  # top to bottom; "snowfall" also supported
MIN_COVERAGE = 0.9  # drop years with less than this fraction of days present

# Output
# Placeholders: {period}, {location}, {start}, {end}
TITLE = "{period} Mean Temperature – {location} {start}–{end}"
OUTPUT_NAME = "montreal_november"
FIG_FORMATS = ["png"]
DPI = 300
AUTHOR = "Mitchell Dickau"
DATA_SOURCE = "Environment and Climate Change Canada, Montréal–Trudeau Airport"

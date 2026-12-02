"""Config: Montréal mean temperature over 18 Nov – 1 Dec (two weeks) each year."""

# Reuse stations, output settings, etc. from the November config
from configs.november import *  # noqa: F401,F403

# Analysis: a day window ("MM-DD", inclusive) takes priority over MONTH
DAY_RANGE = ("11-18", "12-01")
MONTH = None
PERIOD_LABEL = "18 Nov–1 Dec"

# Output
OUTPUT_NAME = "montreal_late_november"

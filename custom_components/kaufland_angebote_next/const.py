"""Constants for the Kaufland Angebote (nächste Woche) integration."""

from __future__ import annotations

DOMAIN = "kaufland_angebote_next"

DEFAULT_NAME = "Kaufland Angebote nächste Woche"

MANUFACTURER = "Kaufland"
MODEL = "Angebote (nächste Woche)"

ATTRIBUTION = "Daten von filiale.kaufland.de (inoffiziell)"

#: Overview page of the offers. ``kloffer-week=next`` makes the page render the
#: upcoming offer week (the "Nächste Woche" tab) and adds the complete preview
#: of that week to the embedded page data.
OFFERS_URL = "https://filiale.kaufland.de/angebote/uebersicht.html"
OFFERS_PARAMS = {"kloffer-week": "next"}

CONF_NAME = "name"
CONF_SCAN_INTERVAL = "scan_interval"

DEFAULT_SCAN_INTERVAL_HOURS = 6
MIN_SCAN_INTERVAL_HOURS = 1
MAX_SCAN_INTERVAL_HOURS = 24

REQUEST_TIMEOUT = 60

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)

HEADERS = {
    "User-Agent": USER_AGENT,
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "de-DE,de;q=0.9,en;q=0.5",
}

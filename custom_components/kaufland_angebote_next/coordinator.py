"""Data update coordinator for the Kaufland Angebote (nächste Woche) integration."""

from __future__ import annotations

import asyncio
import logging
from datetime import timedelta
from typing import Any

from aiohttp import ClientError
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import (
    CONF_SCAN_INTERVAL,
    DEFAULT_SCAN_INTERVAL_HOURS,
    DOMAIN,
    HEADERS,
    OFFERS_PARAMS,
    OFFERS_URL,
    REQUEST_TIMEOUT,
)
from .parser import KauflandOffersData, KauflandParserError, parse_next_week_offers

_LOGGER = logging.getLogger(__name__)


def entry_config(entry: ConfigEntry) -> dict[str, Any]:
    """Return entry data overridden by the entry options."""
    config: dict[str, Any] = dict(entry.data)
    config.update(entry.options)
    return config


class KauflandNextWeekCoordinator(DataUpdateCoordinator[KauflandOffersData]):
    """Fetch the Kaufland offers page and keep the upcoming week's offers."""

    config_entry: ConfigEntry

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        """Initialize the coordinator."""
        config = entry_config(entry)
        interval = config.get(CONF_SCAN_INTERVAL) or DEFAULT_SCAN_INTERVAL_HOURS
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=timedelta(hours=float(interval)),
        )

    async def _async_update_data(self) -> KauflandOffersData:
        """Download the offers page and parse the upcoming week."""
        session = async_get_clientsession(self.hass)
        try:
            async with asyncio.timeout(REQUEST_TIMEOUT):
                response = await session.get(
                    OFFERS_URL, params=OFFERS_PARAMS, headers=HEADERS
                )
                response.raise_for_status()
                payload = await response.read()
        except (TimeoutError, ClientError) as err:
            raise UpdateFailed(
                f"Kaufland-Angebotsseite konnte nicht geladen werden: {err}"
            ) from err

        try:
            data: KauflandOffersData = await self.hass.async_add_executor_job(
                parse_next_week_offers, payload
            )
        except KauflandParserError as err:
            raise UpdateFailed(str(err)) from err

        if not data.offers:
            _LOGGER.warning(
                "Auf der Kaufland-Angebotsseite sind derzeit keine Angebote für "
                "die kommende Woche veröffentlicht"
            )

        return data

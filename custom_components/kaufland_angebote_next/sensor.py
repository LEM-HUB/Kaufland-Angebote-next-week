"""Sensor platform for the Kaufland Angebote (nächste Woche) integration."""

from __future__ import annotations

from datetime import date, datetime, time
from typing import Any

from homeassistant.components.sensor import SensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util

from . import KauflandConfigEntry
from .const import ATTRIBUTION, DOMAIN, MANUFACTURER, MODEL, OFFERS_URL
from .coordinator import KauflandNextWeekCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: KauflandConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Kaufland next week sensor."""
    async_add_entities([KauflandNextWeekSensor(entry.runtime_data, entry)])


def _as_datetime(day: date | None, at: time) -> datetime | None:
    """Return a timezone-aware datetime for a date of the offer week."""
    if day is None:
        return None
    return datetime.combine(day, at, tzinfo=dt_util.DEFAULT_TIME_ZONE)


class KauflandNextWeekSensor(
    CoordinatorEntity[KauflandNextWeekCoordinator], SensorEntity
):
    """The offers of the upcoming Kaufland week."""

    _attr_has_entity_name = True
    _attr_name = None
    _attr_icon = "mdi:cart-percent"
    _attr_native_unit_of_measurement = "items"

    #: The offer list is far larger than the recorder's 16 KiB limit for state
    #: attributes. Keeping it out of the database avoids the recorder warning
    #: and the database load; templates and cards still see the full attribute.
    _unrecorded_attributes = frozenset({"discounts"})

    def __init__(
        self, coordinator: KauflandNextWeekCoordinator, entry: KauflandConfigEntry
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self._attr_unique_id = f"{entry.entry_id}_offers"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title,
            manufacturer=MANUFACTURER,
            model=MODEL,
            entry_type=DeviceEntryType.SERVICE,
            configuration_url=OFFERS_URL,
        )

    @property
    def native_value(self) -> int:
        """Return the number of offers of the upcoming week."""
        return len(self.coordinator.data.offers)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the upcoming offers and their validity window."""
        data = self.coordinator.data
        now = dt_util.now()
        starts_at = _as_datetime(data.valid_from, time.min)
        ends_at = _as_datetime(data.valid_until, time(23, 59, 59))

        return {
            "market_id": "national",
            "national": True,
            "store": "Kaufland Deutschland",
            "valid_from": data.valid_from.isoformat() if data.valid_from else None,
            "valid_until": data.valid_until.isoformat() if data.valid_until else None,
            #: The offers become valid at the start of their first day.
            "starts_at": starts_at.isoformat() if starts_at else None,
            "ends_at": ends_at.isoformat() if ends_at else None,
            "days_until_valid": (
                (data.valid_from - now.date()).days if data.valid_from else None
            ),
            "active": bool(starts_at and now >= starts_at),
            "offer_week": (
                f"{data.valid_from.isoformat()} - {data.valid_until.isoformat()}"
                if data.valid_from and data.valid_until
                else None
            ),
            "categories": data.category_labels,
            "discounts": [offer.as_dict() for offer in data.offers],
            "attribution": ATTRIBUTION,
        }

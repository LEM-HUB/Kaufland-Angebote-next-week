"""The Kaufland Angebote (nächste Woche) integration."""

from __future__ import annotations

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .coordinator import KauflandNextWeekCoordinator

PLATFORMS: list[Platform] = [Platform.SENSOR]

KauflandConfigEntry = ConfigEntry[KauflandNextWeekCoordinator]


async def async_setup_entry(hass: HomeAssistant, entry: KauflandConfigEntry) -> bool:
    """Set up Kaufland Angebote (nächste Woche) from a config entry."""
    coordinator = KauflandNextWeekCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()

    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(_async_reload_entry))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: KauflandConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def _async_reload_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload the entry after its options changed."""
    await hass.config_entries.async_reload(entry.entry_id)

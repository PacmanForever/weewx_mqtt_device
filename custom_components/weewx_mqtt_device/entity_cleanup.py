"""Helpers for cleaning up stale station entities."""

from __future__ import annotations

from datetime import timedelta

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er
from homeassistant.util import dt as dt_util

from .const import DOMAIN


def remove_stale_entities(hass: HomeAssistant, entry: ConfigEntry) -> int:
    """Remove unavailable entities or those whose last report is over 24h old."""
    registry = er.async_get(hass)
    cutoff = dt_util.utcnow() - timedelta(hours=24)
    removed = 0

    for registry_entry in tuple(registry.entities.values()):
        if (
            registry_entry.config_entry_id != entry.entry_id
            or registry_entry.platform != DOMAIN
            or registry_entry.domain not in {"sensor", "binary_sensor"}
        ):
            continue

        state = hass.states.get(registry_entry.entity_id)
        if state is None or (
            state.state != "unavailable" and state.last_reported >= cutoff
        ):
            continue

        registry.async_remove(registry_entry.entity_id)
        removed += 1

    return removed

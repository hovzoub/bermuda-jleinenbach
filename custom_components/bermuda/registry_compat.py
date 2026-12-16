# Copyright (c) 2026 Bermuda contributors
"""Resolve scanner devices using config entry ownership."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers.device_registry import DeviceEntry, DeviceRegistry


def owner_domain(hass: HomeAssistant, device: DeviceEntry) -> str | None:
    """Use the owning config entry even when identifiers overlap."""
    entry = hass.config_entries.async_get_entry(device.config_entry_id)
    return entry.domain if entry is not None else None


def scanner_matches(
    hass: HomeAssistant,
    registry: DeviceRegistry,
    connections: set[tuple[str, str]],
    domains: tuple[str, ...],
) -> list[DeviceEntry]:
    """Exclude foreign records and choose consistently across registry orderings."""
    ranked: dict[str, tuple[int, DeviceEntry]] = {}
    for device in registry.async_get_devices(connections=connections):
        domain = owner_domain(hass, device)
        if domain in domains:
            ranked[device.id] = (domains.index(domain), device)

    def priority(pair: tuple[int, DeviceEntry]) -> tuple[int, bool, bool, str]:
        rank, device = pair
        return rank, device.area_id is None, device.name_by_user is None, device.id

    return [device for _, device in sorted(ranked.values(), key=priority)]


def scanner_device(
    hass: HomeAssistant,
    registry: DeviceRegistry,
    connections: set[tuple[str, str]],
    domains: tuple[str, ...] = ("esphome", "shelly", "bluetooth"),
) -> DeviceEntry | None:
    """Select the first scanner owned by a supported integration."""
    matches = scanner_matches(hass, registry, connections, domains)
    return matches[0] if matches else None

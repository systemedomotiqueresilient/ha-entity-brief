"""Réparations proposées par Entity Brief.

Seule celle du Hub SDR a un flow. La réparation Watchman est une simple information
(0.11.1) : Entity Brief n'écrit jamais dans la configuration de Watchman.
"""

from __future__ import annotations

from typing import Any

from homeassistant.components.repairs import ConfirmRepairFlow, RepairsFlow
from homeassistant.core import HomeAssistant

from . import hub_sdr


async def async_create_fix_flow(
    hass: HomeAssistant, issue_id: str, data: dict[str, Any] | None
) -> RepairsFlow:
    flow = await hub_sdr.async_create_fix_flow(hass, issue_id, data)
    if flow is not None:
        return flow  # regroupement dans le Hub SDR
    return ConfirmRepairFlow()

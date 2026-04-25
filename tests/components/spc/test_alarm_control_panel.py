"""Tests for Vanderbilt SPC component."""

from unittest.mock import AsyncMock

from pyspcwebgw.const import AreaMode

from homeassistant.components.alarm_control_panel import AlarmControlPanelState
from homeassistant.components.spc.const import CONF_API_URL, CONF_WS_URL, DOMAIN
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from tests.common import MockConfigEntry


async def test_update_alarm_device(hass: HomeAssistant, mock_client: AsyncMock) -> None:
    """Test that alarm panel state changes on incoming websocket data."""

    config_entry = MockConfigEntry(
        domain=DOMAIN,
        unique_id="localhost",
        data={CONF_API_URL: "http://localhost/", CONF_WS_URL: "ws://localhost/"},
    )
    config_entry.add_to_hass(hass)

    assert await hass.config_entries.async_setup(config_entry.entry_id) is True
    await hass.async_block_till_done()

    entity_id = "alarm_control_panel.house"

    assert hass.states.get(entity_id).state == AlarmControlPanelState.ARMED_AWAY
    assert hass.states.get(entity_id).attributes["changed_by"] == "Sven"

    entity_registry = er.async_get(hass)
    assert entity_registry.async_get(entity_id).unique_id == "localhost_area_1"
    assert (
        entity_registry.async_get("binary_sensor.front_door").unique_id
        == "localhost_zone_1"
    )

    mock_area = mock_client.return_value.areas["1"]

    mock_area.mode = AreaMode.UNSET
    mock_area.last_changed_by = "Anna"

    await mock_client.call_args_list[-1][1]["async_callback"](mock_area)
    await hass.async_block_till_done()

    assert hass.states.get(entity_id).state == AlarmControlPanelState.DISARMED
    assert hass.states.get(entity_id).attributes["changed_by"] == "Anna"

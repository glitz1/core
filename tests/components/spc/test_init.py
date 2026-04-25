"""Tests for Vanderbilt SPC component."""

from unittest.mock import AsyncMock

from homeassistant.components.spc.const import CONF_API_URL, CONF_WS_URL, DOMAIN
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.setup import async_setup_component

from tests.common import MockConfigEntry


async def test_valid_device_config(hass: HomeAssistant, mock_client: AsyncMock) -> None:
    """Test valid YAML config is imported."""
    config = {
        DOMAIN: {CONF_API_URL: "http://localhost/", CONF_WS_URL: "ws://localhost/"}
    }

    assert await async_setup_component(hass, "spc", config) is True
    await hass.async_block_till_done()
    assert len(hass.config_entries.async_entries(DOMAIN)) == 1


async def test_invalid_device_config(
    hass: HomeAssistant, mock_client: AsyncMock
) -> None:
    """Test invalid YAML config."""
    config = {DOMAIN: {CONF_API_URL: "http://localhost/"}}

    assert await async_setup_component(hass, "spc", config) is False


async def test_setup_entry_load_parameters_fails(
    hass: HomeAssistant, mock_client: AsyncMock
) -> None:
    """Test config entry setup failure when parameters cannot be loaded."""
    mock_client.return_value.async_load_parameters.return_value = False
    config_entry = MockConfigEntry(
        domain=DOMAIN,
        unique_id="localhost",
        data={CONF_API_URL: "http://localhost/", CONF_WS_URL: "ws://localhost/"},
    )
    config_entry.add_to_hass(hass)

    try:
        await hass.config_entries.async_setup(config_entry.entry_id)
    except ConfigEntryNotReady:
        pass
    else:
        raise AssertionError("Expected ConfigEntryNotReady")

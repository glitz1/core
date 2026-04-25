"""Tests for Vanderbilt SPC config flow."""

from unittest.mock import AsyncMock

from homeassistant.components.spc.const import CONF_API_URL, CONF_WS_URL, DOMAIN
from homeassistant.config_entries import SOURCE_USER
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType


async def test_user_flow(hass: HomeAssistant, mock_client: AsyncMock) -> None:
    """Test the user config flow."""
    data = {CONF_API_URL: "http://localhost/", CONF_WS_URL: "ws://localhost/"}

    result = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_USER}, data=data
    )

    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Vanderbilt SPC (localhost)"
    assert result["data"] == data


async def test_user_flow_cannot_connect(
    hass: HomeAssistant, mock_client: AsyncMock
) -> None:
    """Test the user config flow handles connection errors."""
    mock_client.return_value.async_load_parameters.return_value = False

    result = await hass.config_entries.flow.async_init(
        DOMAIN,
        context={"source": SOURCE_USER},
        data={CONF_API_URL: "http://localhost/", CONF_WS_URL: "ws://localhost/"},
    )

    assert result["type"] is FlowResultType.FORM
    assert result["errors"] == {"base": "cannot_connect"}

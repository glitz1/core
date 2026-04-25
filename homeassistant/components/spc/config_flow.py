"""Config flow for Vanderbilt SPC."""

from __future__ import annotations

import logging
from typing import Any
from urllib.parse import urlparse

from pyspcwebgw import SpcWebGateway
import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.core import HomeAssistant
from homeassistant.helpers import aiohttp_client

from .const import CONF_API_URL, CONF_WS_URL, DOMAIN

_LOGGER = logging.getLogger(__name__)


def _gateway_id(api_url: str) -> str:
    """Return a stable identifier for the SPC Web Gateway."""
    parsed_url = urlparse(api_url)
    return parsed_url.netloc or api_url


def _gateway_title(api_url: str) -> str:
    """Return a title for the SPC Web Gateway config entry."""
    gateway_id = _gateway_id(api_url)
    return f"Vanderbilt SPC ({gateway_id})"


async def _async_validate_input(
    hass: HomeAssistant, user_input: dict[str, Any]
) -> None:
    """Validate the user input allows us to connect."""
    session = aiohttp_client.async_get_clientsession(hass)
    spc = SpcWebGateway(
        loop=hass.loop,
        session=session,
        api_url=user_input[CONF_API_URL],
        ws_url=user_input[CONF_WS_URL],
        async_callback=None,
    )

    if not await spc.async_load_parameters():
        raise CannotConnect


class CannotConnect(Exception):
    """Error to indicate we cannot connect."""


class SpcConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a Vanderbilt SPC config flow."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle a flow initialized by the user."""
        return await self._async_handle_step(user_input)

    async def async_step_import(
        self, user_input: dict[str, Any]
    ) -> ConfigFlowResult:
        """Handle import from YAML."""
        return await self._async_handle_step(user_input)

    async def _async_handle_step(
        self, user_input: dict[str, Any] | None
    ) -> ConfigFlowResult:
        """Handle a config flow step."""
        errors: dict[str, str] = {}

        if user_input is not None:
            await self.async_set_unique_id(_gateway_id(user_input[CONF_API_URL]))
            self._abort_if_unique_id_configured()

            try:
                await _async_validate_input(self.hass, user_input)
            except CannotConnect:
                errors["base"] = "cannot_connect"
            except Exception:
                _LOGGER.exception("Unexpected exception during SPC setup")
                errors["base"] = "unknown"
            else:
                return self.async_create_entry(
                    title=_gateway_title(user_input[CONF_API_URL]),
                    data=user_input,
                )

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_API_URL): str,
                    vol.Required(CONF_WS_URL): str,
                }
            ),
            errors=errors,
        )

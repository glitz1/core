"""Support for Vanderbilt (formerly Siemens) SPC alarm systems."""

from dataclasses import dataclass

from pyspcwebgw import SpcWebGateway
from pyspcwebgw.area import Area
from pyspcwebgw.zone import Zone
import voluptuous as vol

from homeassistant.config_entries import ConfigEntry, SOURCE_IMPORT
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from homeassistant.helpers import aiohttp_client, config_validation as cv
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.typing import ConfigType

from .const import (
    CONF_API_URL,
    CONF_WS_URL,
    DOMAIN,
    SIGNAL_UPDATE_ALARM,
    SIGNAL_UPDATE_SENSOR,
)

PLATFORMS = [Platform.ALARM_CONTROL_PANEL, Platform.BINARY_SENSOR]

CONFIG_SCHEMA = vol.Schema(
    {
        DOMAIN: vol.Schema(
            {
                vol.Required(CONF_WS_URL): cv.string,
                vol.Required(CONF_API_URL): cv.string,
            }
        )
    },
    extra=vol.ALLOW_EXTRA,
)


@dataclass
class SpcData:
    """Runtime data for the Vanderbilt SPC integration."""

    api: SpcWebGateway


type SpcConfigEntry = ConfigEntry[SpcData]


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Set up the SPC component."""
    if DOMAIN not in config:
        return True

    hass.async_create_task(
        hass.config_entries.flow.async_init(
            DOMAIN,
            context={"source": SOURCE_IMPORT},
            data=config[DOMAIN],
        )
    )

    return True


async def async_setup_entry(hass: HomeAssistant, entry: SpcConfigEntry) -> bool:
    """Set up Vanderbilt SPC from a config entry."""
    async def async_update_callback(spc_object):
        if isinstance(spc_object, Area):
            async_dispatcher_send(hass, SIGNAL_UPDATE_ALARM.format(spc_object.id))
        elif isinstance(spc_object, Zone):
            async_dispatcher_send(hass, SIGNAL_UPDATE_SENSOR.format(spc_object.id))

    session = aiohttp_client.async_get_clientsession(hass)

    spc = SpcWebGateway(
        loop=hass.loop,
        session=session,
        api_url=entry.data[CONF_API_URL],
        ws_url=entry.data[CONF_WS_URL],
        async_callback=async_update_callback,
    )

    if not await spc.async_load_parameters():
        raise ConfigEntryNotReady("Failed to load area/zone information from SPC")

    entry.runtime_data = SpcData(api=spc)

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    # Start listening for incoming events after the entities have subscribed.
    spc.start()

    return True


async def async_unload_entry(hass: HomeAssistant, entry: SpcConfigEntry) -> bool:
    """Unload a Vanderbilt SPC config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)

    if unload_ok:
        entry.runtime_data.api.stop()

    return unload_ok

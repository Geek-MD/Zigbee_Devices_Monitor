"""Zigbee Devices Monitor integration."""

from __future__ import annotations

import probatio

from homeassistant.auth.permissions.const import POLICY_CONTROL
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import ATTR_ENTITY_ID, Platform
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import ServiceValidationError, Unauthorized
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import entity_registry as er

from .const import (
    CONF_DEVICE_ID,
    CONF_RECOVERY_TIMEOUT,
    CONF_REDISCOVER_DELAY,
    CONF_REDISCOVER_TRIES,
    CONF_ZHA_ENTITY_ID,
    DATA_MONITOR,
    DEFAULT_RECOVERY_TIMEOUT,
    DEFAULT_REDISCOVER_DELAY,
    DEFAULT_REDISCOVER_TRIES,
    DOMAIN,
    SERVICE_REINTERVIEW_DEVICE,
)

PLATFORMS: list[Platform] = [Platform.BINARY_SENSOR]
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)
REINTERVIEW_SCHEMA = probatio.Schema(
    {
        probatio.Exclusive(CONF_DEVICE_ID, "zha_target"): str,
        probatio.Exclusive(CONF_ZHA_ENTITY_ID, "zha_target"): str,
        # Older automations include the monitor in target.entity_id.
        probatio.Optional(ATTR_ENTITY_ID): cv.entity_ids_or_uuids,
        probatio.Optional(
            CONF_REDISCOVER_TRIES, default=DEFAULT_REDISCOVER_TRIES
        ): probatio.All(probatio.Coerce(int), probatio.Range(min=1)),
        probatio.Optional(
            CONF_REDISCOVER_DELAY, default=DEFAULT_REDISCOVER_DELAY
        ): probatio.All(probatio.Coerce(float), probatio.Range(min=0)),
        probatio.Optional(
            CONF_RECOVERY_TIMEOUT, default=DEFAULT_RECOVERY_TIMEOUT
        ): probatio.All(probatio.Coerce(int), probatio.Range(min=1)),
    }
)


async def async_setup(hass: HomeAssistant, config: dict) -> bool:
    """Register the single-device recovery action."""

    async def async_reinterview_device(call: ServiceCall) -> None:
        monitor = hass.data.get(DATA_MONITOR)
        if monitor is None:
            raise ServiceValidationError(
                "The Zigbee Devices Monitor sensor is unavailable."
            )

        if (user_id := call.context.user_id) is not None:
            user = await hass.auth.async_get_user(user_id)
            if user is None or not user.permissions.check_entity(
                monitor.entity_id, POLICY_CONTROL
            ):
                raise Unauthorized(context=call.context, entity_id=monitor.entity_id)

        device_id = call.data.get(CONF_DEVICE_ID)
        entity_id = call.data.get(CONF_ZHA_ENTITY_ID)
        if (legacy_ids := call.data.get(ATTR_ENTITY_ID)) is not None:
            try:
                legacy_targets = er.async_validate_entity_ids(er.async_get(hass), legacy_ids)
            except probatio.Invalid as err:
                raise ServiceValidationError("The monitor target no longer exists.") from err
            if entity_id is not None or monitor.entity_id not in legacy_targets:
                raise ServiceValidationError(
                    "Select a ZHA device or use the Device entity field."
                )

        if entity_id is not None:
            registry = er.async_get(hass)
            try:
                resolved_id = er.async_validate_entity_id(registry, entity_id)
            except probatio.Invalid as err:
                raise ServiceValidationError("Select a valid ZHA entity.") from err
            entity = registry.async_get(resolved_id)
            if entity is None or entity.platform != "zha" or entity.device_id is None:
                raise ServiceValidationError(
                    "Select an entity associated with a ZHA device."
                )
            device_id = entity.device_id

        if not device_id:
            raise ServiceValidationError("Select one ZHA device or entity to re-interview.")

        await monitor.async_reinterview_device(
            device_id,
            call.data[CONF_REDISCOVER_TRIES],
            call.data[CONF_REDISCOVER_DELAY],
            call.data[CONF_RECOVERY_TIMEOUT],
        )

    hass.services.async_register(
        DOMAIN,
        SERVICE_REINTERVIEW_DEVICE,
        async_reinterview_device,
        schema=REINTERVIEW_SCHEMA,
    )
    return True


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Zigbee Devices Monitor from a config entry."""
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(entry.add_update_listener(async_reload_entry))
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)


async def async_reload_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload config entry when options change."""
    await async_unload_entry(hass, entry)
    await async_setup_entry(hass, entry)

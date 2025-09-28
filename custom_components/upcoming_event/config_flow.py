"""Config flow for the Upcoming Event sensor integration."""
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.const import CONF_NAME, CONF_SCAN_INTERVAL
from homeassistant.core import callback

from .const import (CONF_EXCLUSIONS, CONF_INCLUSIONS, CONF_SENSOR_NAME,
                    CONF_URL, DEFAULT_EXCLUSIONS, DEFAULT_INCLUSIONS,
                    DEFAULT_NAME, DEFAULT_SCAN_INTERVAL, DEFAULT_URL, DOMAIN)

DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_URL, default=DEFAULT_URL): str,
        vol.Optional(CONF_SENSOR_NAME, default=DEFAULT_NAME): str,
        vol.Optional(CONF_SCAN_INTERVAL, default=DEFAULT_SCAN_INTERVAL): int,
    }
)

class UpcomingEventConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Upcoming Event."""

    VERSION = 1

    async def async_step_user(self, user_input=None):
        """Handle the initial step."""
        errors = {}
        if user_input is not None:
            if not user_input.get(CONF_URL):
                errors["base"] = "invalid_url"
            title = user_input.get(CONF_SENSOR_NAME) or DEFAULT_NAME

            return self.async_create_entry(
                title=title, 
                data=user_input, 
                options={
                    CONF_INCLUSIONS: DEFAULT_INCLUSIONS,
                    CONF_EXCLUSIONS: DEFAULT_EXCLUSIONS,
                }
            )

        return self.async_show_form(
            step_id="user", 
            data_schema=DATA_SCHEMA, 
            errors=errors
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry):
        """Get the options flow."""
        return UpcomingEventOptionsFlowHandler(config_entry)


class UpcomingEventOptionsFlowHandler(config_entries.OptionsFlow):
    """Handle options flow for Upcoming Event."""

    def __init__(self, config_entry: config_entries.ConfigEntry) -> None:
        """Initialize options flow."""
        self.config_entry = config_entry

    async def async_step_init(self, user_input=None):
        """Handle options flow init step."""
        if user_input is not None:
            return self.async_create_entry(title="", data=user_input)

        options = self.config_entry.options
        
        options_schema = vol.Schema(
            {
                vol.Optional(
                    CONF_INCLUSIONS,
                    default=options.get(CONF_INCLUSIONS, DEFAULT_INCLUSIONS),
                ): str,
                vol.Optional(
                    CONF_EXCLUSIONS,
                    default=options.get(CONF_EXCLUSIONS, DEFAULT_EXCLUSIONS),
                ): str,
            }
        )

        return self.async_show_form(
            step_id="init",
            data_schema=options_schema,
            description_placeholders={
                "inclusions_info": "Comma-separated list of keywords (e.g., 'National, Day'). Only events containing these will be included. Leave blank for no inclusion filter.",
                "exclusions_info": "Comma-separated list of keywords (e.g., 'Local, Observance'). Events containing these will be excluded, even if they match inclusions."
            }
        )

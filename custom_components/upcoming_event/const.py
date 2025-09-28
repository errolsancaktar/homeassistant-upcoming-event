"""Constants for the Upcoming Event sensor integration."""
from typing import Final

DOMAIN: Final = "upcoming_event"
DEFAULT_NAME: Final = "Upcoming Event"
DEFAULT_SCAN_INTERVAL: Final = 86400
DEFAULT_URL: Final = (
    "https://calendar.google.com/calendar/ical/en.usa%23holiday%40group.v.calendar.google.com/public/basic.ics"
)
DEFAULT_LOOKAHEAD_DAYS: Final = 365
CONF_URL: Final = "url"
CONF_SENSOR_NAME: Final = "sensor_name"
CONF_INCLUSIONS: Final = "inclusions"
CONF_EXCLUSIONS: Final = "exclusions"
DEFAULT_INCLUSIONS: Final = ""
DEFAULT_EXCLUSIONS: Final = ""
ATTR_EVENT_NAME: Final = "event_name"
ATTR_DAYS_REMAINING: Final = "days_remaining"
ATTR_DATE: Final = "date"

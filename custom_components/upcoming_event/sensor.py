"""Sensor platform for the Upcoming Event integration."""
import logging
import re
from datetime import date, datetime, timedelta
from typing import Any

import icalendar
from aiohttp import ClientError, ClientSession, ClientTimeout
from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_SCAN_INTERVAL
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.typing import StateType
from homeassistant.util import dt

from .const import (ATTR_DATE, ATTR_DAYS_REMAINING, ATTR_EVENT_NAME,
                    CONF_EXCLUSIONS, CONF_INCLUSIONS, CONF_SENSOR_NAME,
                    CONF_URL, DEFAULT_LOOKAHEAD_DAYS, DEFAULT_SCAN_INTERVAL,
                    DOMAIN)

_LOGGER = logging.getLogger(__name__)

async def async_setup_entry(
    hass: HomeAssistant,
    config_entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Upcoming Event sensor platform."""
    
    config = {**config_entry.data, **config_entry.options}
    
    url = config.get(CONF_URL)
    name = config.get(CONF_SENSOR_NAME)
    scan_interval_sec = config_entry.data.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL)
    
    async_add_entities([
        NextHolidaySensor(
            hass,
            config_entry.entry_id,
            name,
            url,
            config.get(CONF_INCLUSIONS, ""),
            config.get(CONF_EXCLUSIONS, ""),
            timedelta(seconds=scan_interval_sec),
        )
    ], True)


class NextHolidaySensor(SensorEntity):
    """Representation of the Upcoming Event sensor."""

    _attr_icon = "mdi:calendar-star"
    _attr_should_poll = True
    def __init__(
        self,
        hass: HomeAssistant,
        entry_id: str,
        name: str,
        url: str,
        inclusions_str: str,
        exclusions_str: str,
        scan_interval: timedelta,
    ) -> None:
        """Initialize the sensor."""
        self._hass = hass
        self._url = url
        self._attr_name = name
        self._attr_unique_id = f"{DOMAIN}_{entry_id}_upcoming_event"
        self._attr_state = None
        self._attr_extra_state_attributes = {}
        self.scan_interval = scan_interval
        self._inclusions = self._prepare_filters(inclusions_str)
        self._exclusions = self._prepare_filters(exclusions_str)
        self._next_event_date: date | None = None
        self._next_event_name: str | None = None

    def _prepare_filters(self, filter_str: str) -> list[re.Pattern]:
        """Convert a comma-separated string into a list of compiled regex patterns."""
        if not filter_str:
            return []
        patterns = [
            re.compile(keyword.strip(), re.IGNORECASE) 
            for keyword in filter_str.split(",") 
            if keyword.strip()
        ]
        return patterns

    def _is_event_included(self, summary: str) -> bool:
        """Check if an event summary matches inclusion/exclusion rules."""
        if any(p.search(summary) for p in self._exclusions):
            _LOGGER.debug(f"Event '{summary}' excluded by filter.")
            return False
        if self._inclusions:
            if not any(p.search(summary) for p in self._inclusions):
                _LOGGER.debug(f"Event '{summary}' did not match inclusion filter.")
                return False
        
        return True

    async def async_update(self) -> None:
        """Fetch the ICS data and update the sensor state."""
        _LOGGER.debug(f"Fetching calendar data from {self._url}")
        session: ClientSession = async_get_clientsession(self._hass)
        try:
            timeout = ClientTimeout(total=30)
            async with session.get(self._url, timeout=timeout) as response:
                response.raise_for_status()
                ics_data = await response.text()
        except (ClientError, ClientTimeout, Exception) as err:
            _LOGGER.error(f"Error fetching ICS calendar from {self._url}: {err}")
            return
        try:
            calendar = icalendar.Calendar.from_ical(ics_data)
        except ValueError as err:
            _LOGGER.error(f"Error parsing ICS calendar: {err}")
            return
        now = dt.now()
        today = now.date()
        lookahead_limit = today + timedelta(days=DEFAULT_LOOKAHEAD_DAYS)

        next_event = None
        for component in calendar.walk():
            if component.name != "VEVENT":
                continue
            summary = str(component.get("summary", "Unknown Event"))
            if not self._is_event_included(summary):
                continue
            dtstart = component.get("dtstart")
            if not dtstart:
                continue
            event_date: date
            if isinstance(dtstart.dt, datetime):
                event_date = dt.as_local(dtstart.dt).date()
            else:
                event_date = dtstart.dt
            if event_date < today:
                continue
            if event_date > lookahead_limit:
                continue
            if next_event is None or event_date < next_event.get("date"):
                next_event = {
                    "date": event_date,
                    "name": summary,
                }
        if next_event:
            self._next_event_date = next_event["date"]
            self._next_event_name = next_event["name"]
            days_remaining = (self._next_event_date - today).days
            self._attr_native_value = self._next_event_name
            self._attr_state = "test"
            self._attr_extra_state_attributes = {
                ATTR_EVENT_NAME: self._next_event_name,
                ATTR_DAYS_REMAINING: days_remaining,
                ATTR_DATE: self._next_event_date.strftime("%B %d, %Y"),
            }
            _LOGGER.info(f"Updated sensor {self.name}: Next Event is {self._next_event_name} on {self._next_event_date}")
        else:
            self._attr_native_value = "unknown"
            self._attr_extra_state_attributes = {
                ATTR_EVENT_NAME: "None Found",
                ATTR_DAYS_REMAINING: DEFAULT_LOOKAHEAD_DAYS,
                ATTR_DATE: "N/A",
            }
            _LOGGER.debug(f"No upcoming holiday found for {self.name}.")

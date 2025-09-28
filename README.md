# Upcoming Event Sensor

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-orange.svg?style=for-the-badge)](https://github.com/YOUR_GITHUB_USER/YOUR_REPO_NAME)

A Home Assistant custom integration that creates a sensor to track the **next upcoming event** from an **iCalendar (.ics) URL**. It's perfect for monitoring public holidays, trash collection days, or specific events from your personal calendar.

---

## 🚀 Features

* **iCalendar Support:** Parses any publicly accessible `.ics` calendar URL.
* **Next Event Tracking:** The sensor's state is the **name of the next event**.
* **Flexible Filtering:** Use powerful regex-based inclusion and exclusion lists to define precisely which events you want to track.
* **Detailed Attributes:** Provides attributes for the exact event name, date, and **days remaining** until the event.

---

## ⚙️ Installation

### 1. Install via HACS

1.  In Home Assistant, go to **HACS** $\rightarrow$ **Integrations**.
2.  Click the three dots in the top right and select **Custom repositories**.
3.  Enter the URL of this repository (e.g., `https://github.com/YOUR_GITHUB_USER/YOUR_REPO_NAME`) and select **Integration** as the category.
4.  Click **ADD**.
5.  Search for and install the **Upcoming Event Sensor** integration.
6.  **Restart** Home Assistant.

### 2. Configure the Integration

1.  In Home Assistant, go to **Settings** $\rightarrow$ **Devices & Services** $\rightarrow$ **Integrations**.
2.  Click **ADD INTEGRATION**.
3.  Search for **Upcoming Event Sensor**.
4.  Follow the setup prompts:

| Field | Description | Example |
| :--- | :--- | :--- |
| **Sensor Name** | The display name for your sensor (e.g., `Next Holiday`). | `sensor.next_holiday` |
| **iCalendar URL** | The public web address for your `.ics` file. | `https://calendar.google.com/calendar/ical/public...` |
| **Inclusion Keywords (Regex)** | Comma-separated list of keywords that an event **must** contain to be counted. Leave blank to include all. | `Holiday, Day Off` |
| **Exclusion Keywords (Regex)** | Comma-separated list of keywords that an event **must not** contain. | `Canceled, Tentative` |
| **Scan Interval (Seconds)** | How often the calendar should be fetched. | `86400` (for once a day) |

---

## ✨ Sensor State and Attributes

The integration creates a sensor entity with the name you provided (e.g., `sensor.next_holiday`).

| State Property | Description | Example Value |
| :--- | :--- | :--- |
| **State** | The name of the next event. If none found, the state is `unknown`. | `Christmas Day` |
| **Icon** | | `mdi:calendar-star` |
| **Attribute: `event_name`** | The full name of the event. | `Christmas Day` |
| **Attribute: `days_remaining`** | The number of days until the event occurs. | `45` |
| **Attribute: `date`** | The date of the event in a readable format. | `December 25, 2025` |

---

## 🛠️ Troubleshooting

### Event is not showing up

* **Check the Date Range:** The integration uses a default lookahead of **365 days**.
* **Verify Filters:** Double-check your **Inclusion** and **Exclusion** keywords. If an event matches an exclusion, it is ignored. If an inclusion list is provided, the event must match one of those keywords.
* **Logs:** Set the log level for this component to debug in your `configuration.yaml` to see which events are being fetched and filtered:

```yaml
logger:
  default: info
  custom_components.upcoming_event_sensor: debug
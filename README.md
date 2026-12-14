# WeeWX MQTT Device

> **Stable release — v0.5.6.**

[![Marketplace Custom](https://img.shields.io/badge/Marketplace-Custom-orange.svg)](#marketplace-formerly-hacs)
[![Version](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2FPacmanForever%2Fweewx_mqtt_device%2Fmain%2Fcustom_components%2Fweewx_mqtt_device%2Fmanifest.json&query=%24.version&label=Version)](https://github.com/PacmanForever/weewx_mqtt_device)
[![Unit Tests](https://img.shields.io/github/actions/workflow/status/PacmanForever/weewx_mqtt_device/tests.yml?branch=main&job=Unit%20tests&label=Unit%20Tests)](https://github.com/PacmanForever/weewx_mqtt_device/actions/workflows/tests.yml)
[![Component Tests](https://img.shields.io/github/actions/workflow/status/PacmanForever/weewx_mqtt_device/tests.yml?branch=main&job=Component%20tests&label=Component%20Tests)](https://github.com/PacmanForever/weewx_mqtt_device/actions/workflows/tests.yml)
[![Marketplace Validation](https://img.shields.io/github/actions/workflow/status/PacmanForever/weewx_mqtt_device/hacs.yml?branch=main&label=Marketplace%20Validation)](https://github.com/PacmanForever/weewx_mqtt_device/actions/workflows/hacs.yml)
[![Hassfest Validation](https://img.shields.io/github/actions/workflow/status/PacmanForever/weewx_mqtt_device/hassfest.yml?branch=main&label=Hassfest%20Validation)](https://github.com/PacmanForever/weewx_mqtt_device/actions/workflows/hassfest.yml)
[![License](https://img.shields.io/badge/License-GPL--3.0-blue.svg)](LICENSE)
[![Coverage](https://img.shields.io/badge/Coverage-target%20%E2%89%A595%25-blue.svg)](#tests)
[![Home Assistant](https://img.shields.io/badge/Home%20Assistant-2026.2.3-blue.svg)](#tests)
[![Daily Home Assistant Compatibility](https://img.shields.io/github/actions/workflow/status/PacmanForever/weewx_mqtt_device/daily-ha.yml?branch=main&label=Daily%20Home%20Assistant%20Compatibility)](https://github.com/PacmanForever/weewx_mqtt_device/actions/workflows/daily-ha.yml)

This integration maps existing WeeWX MQTT topics to entities, with one weather-station device per configured WeeWX instance.

## Prerequisites

**Home Assistant's MQTT integration must be installed and configured.** This integration depends on it to receive messages and uses the broker connection and credentials configured there. It does not connect to a broker directly or store broker credentials.

WeeWX must already publish the mapped observations to that broker. No WeeWX extension, publisher change, or Docker image rebuild is required.

## Installation

### Marketplace (formerly HACS)

1. In Home Assistant 2026.11 or newer, open **Settings** > **Marketplace**.
2. Search the catalog for **WeeWX MQTT Device** and select **Install**.
3. Complete the setup flow. If you close it, go to **Settings** > **Devices & services** > **Add integration** and search for **WeeWX MQTT Device**.

On Home Assistant 2026.10 or older, search for **WeeWX MQTT Device** in HACS.

### Manual

1. Download this repository.
2. Copy `custom_components/weewx_mqtt_device/` into Home Assistant's `custom_components/` directory.
3. Restart Home Assistant.

## Configuration

1. Configure Home Assistant's MQTT integration and verify that it can connect to the WeeWX broker.
2. Add **WeeWX MQTT Device** from **Settings → Devices & services → Add integration**.
3. Enter a device name and the station's MQTT topic prefix. The default is `weewx`.
4. Choose one output unit per measurement type during setup. Defaults follow Home Assistant's unit system; choose another unit to convert. Wind speed and gust share one unit; accumulated rain values also share one unit. Rain rate has a separate unit.
5. Add another integration entry for each additional WeeWX station, using a distinct topic prefix.
6. Adjust the device name, topic prefix, or unit selections later from the station's options. Values are converted from the source units in the mapping. The options also include a one-time cleanup action for entities that are unavailable or have not reported in over 24 hours.

The supplied mapping's suffixes are used beneath the prefix. For example, prefix `weewx/home` subscribes to `weewx/home/outTemp_C`. The prefix and unit selections are independent for each station. Home Assistant's integration controls can be used to edit or remove a station.

### Screenshots

The setup form asks for a station name, a literal MQTT topic prefix, and one output unit for each measurement type.

![WeeWX MQTT Device setup form showing the station name, MQTT topic prefix, and unit selectors](docs/images/weewx-mqtt-device-setup.png)

After an entry is created, Home Assistant lists the integration and reports its setup status. This example uses a synthetic station without a configured MQTT broker, so the card correctly shows that setup failed.

![Home Assistant integrations page showing the WeeWX MQTT Device card with setup failure](docs/images/weewx-mqtt-device-integration-card.png)

## Supported WeeWX parameters

The integration subscribes to the fixed topic suffixes below under each station's configured prefix. For example, prefix `weewx/home` plus suffix `outTemp_C` subscribes to `weewx/home/outTemp_C`. Only these mapped parameters are supported; arbitrary unlisted WeeWX topics are not discovered automatically.

By default, ambient weather readings describe outdoor conditions. Only observations explicitly named as indoor (`indoor_temperature`, `indoor_humidity`, and `indoor_dew_point`) use indoor readings. Derived values such as apparent temperature, heat index, wind chill, and outdoor dew point are based on outdoor inputs.

An entity is added to Home Assistant only after its first valid MQTT value. A valid `0` or `false` still creates it. A field that is never published does not create an entity. A malformed payload before the first valid value is logged and ignored; after creation, a malformed payload makes that entity **Unavailable**. If a topic goes quiet, the entity keeps its last valid state; there is no stale-data timeout. The mapping is per station, so each configured prefix creates independent entities and values.

The publisher can send these values only when the corresponding sensor, station, or WeeWX extension provides them. The integration does not fabricate values for missing fields.

Binary entities are limited to statuses published by WeeWX, such as battery and alarm states. The integration does not create calculated weather-condition binary sensors.

Station health, station-time, alarm, and publisher-status entities are categorized as **Diagnostics** in Home Assistant: battery status, observation timestamps, sunrise and sunset times, signal reception, archive interval, console battery voltage, rain/inside/outside alarms, and the publisher's `delay`, `ptr`, `status`, and `usUnits` values. Weather measurements and forecast entities remain in the regular entity section.

| Parameter | Topic suffix | Entity value, units, and processing |
| --- | --- | --- |
| Battery OK | `txBatteryStatus` | Binary sensor; `0` is off/not OK. |
| Observation date and time | `dateTime` | Unix timestamp, local date/time (`DD/MM/YY HH:MM:SS`). |
| Observation time | `dateTime` | Unix timestamp, local time (`HH:MM:SS`). |
| Sunrise / sunset | `sunrise`, `sunset` | Unix timestamps, displayed as local time (`HH:MM`). |
| Cloud base | `cloudbase_meter` | Source metres; defaults to m in metric or ft in US customary; 0 decimals. |
| Forecast icon code | `forecastIcon` | Raw numeric code for the forecast icon reported by the station; this integration does not turn it into an icon or text description. |
| Outdoor temperature | `outTemp_C` | Source °C; defaults to the Home Assistant temperature unit; 1 decimal. |
| Heat index / wind chill | `heatindex_C`, `windchill_C` | Source °C; use the shared Home Assistant temperature unit; 1 decimal. |
| Outdoor humidity | `outHumidity` | Percent (`%`); 0 decimals. |
| Dew point | `dewpoint_C` | Source °C; use the shared Home Assistant temperature unit; 1 decimal. |
| Atmospheric pressure | `barometer_mbar` | Source mbar; defaults to hPa in metric or inHg in US customary; configurable as hPa, mbar, or inHg; 0 decimals. |
| Current rain rate | `rainRate_cm_per_hour` | Source cm/h; defaults to mm/h in metric or in/h in US customary; configurable as mm/h or in/h; 1 decimal. |
| Rain in last interval | `rain_cm` | Source cm; defaults to mm in metric or inches in US customary; configurable as mm, cm, or in; force updates even when unchanged. |
| Rain in last hour / today / last 24 hours / month / year | `hourRain_cm`, `dayRain_cm`, `rain24_cm`, `monthRain_cm`, `yearRain_cm` | Source cm; default to mm in metric or inches in US customary; use the shared rain unit; 1 decimal. |
| Wind speed / 5-minute gust | `windSpeed_kph`, `windGust_kph` | Source km/h; defaults to m/s in metric or mph in US customary; configurable as km/h, m/s, mph, or knots; 0 decimals. |
| Wind direction | `windDir` | Creates degree (`°`, rounded to 0 decimals) and localized 16-point compass entities. |
| Station pressure / altimeter setting | `pressure_mbar`, `altimeter_mbar` | Source mbar; defaults to hPa in metric or inHg in US customary; use the shared pressure unit. |
| Apparent temperature / humidex / indoor temperature | `appTemp_C`, `humidex_C`, `inTemp_C` | Source °C; use the shared Home Assistant temperature unit; 1 decimal. |
| Indoor humidity | `inHumidity` | Percent (`%`); 0 decimals. |
| Indoor dew point | `inDewpoint` | Raw numeric value; the topic does not identify its unit. |
| UV index / high UV | `UV`, `highUV` | Numeric index; 1 decimal. |
| Solar radiation / high solar radiation | `radiation_Wpm2`, `highRadiation` | Watts per square metre (`W/m²`); 0 decimals. |
| Illuminance | `illuminance` | Lux (`lx`); 0 decimals. |
| 10-minute wind speed | `windSpeed10_kph` | Source km/h; use the shared wind-speed unit; 0 decimals. |
| Wind gust direction | `windGustDir` | Degrees (`°`); 0 decimals. |
| Wind run | `windrun_km` | Kilometres (`km`); 1 decimal. |
| Rain in storm episode | `stormRain_cm` | Rain accumulated during the storm episode; source cm; defaults to mm in metric or inches in US customary; use the shared rain unit; 1 decimal. |
| Total rain | `rainTotal` | Raw numeric value; the topic does not identify its unit. |
| Evapotranspiration | `ET_cm` | Source cm; defaults to mm in metric or inches in US customary; use the shared rain unit; 1 decimal. |
| Daily / monthly / yearly evapotranspiration | `dayET`, `monthET`, `yearET` | Raw numeric values; the topics do not identify their units; 1 decimal. |
| Console battery voltage | `consBatteryVoltage_volt` | Volts (`V`); 2 decimals. |
| Outdoor sensor battery status | `outTempBatteryStatus` | Raw numeric status code; 0 decimals. |
| Signal reception | `rxCheckPercent` | Percent (`%`); 0 decimals. |
| Forecast rule code | `forecastRule` | Raw numeric identifier for the station's forecast rule; its code is not decoded into a description by this integration. |
| Trend icon code | `trendIcon` | Raw numeric code for the station's trend icon; not translated into an icon or text description. |
| High / low outdoor temperature | `highOutTemp`, `lowOutTemp` | Raw numeric values; the topics do not identify their units; 1 decimal. |
| Water temperature | `watertemp` | Raw numeric value; the topic does not identify its unit; 1 decimal. |
| Leaf temperature | `leafTemp1_C` | Source °C; use the shared Home Assistant temperature unit; 1 decimal. |
| Archive interval | `interval_minute` | Minutes (`min`); 0 decimals. |
| Storm start | `stormStart` | Unix timestamp, displayed as local date/time. |
| Rain, inside, and outside alarms | `rainAlarm`, `insideAlarm`, `outsideAlarm1`–`2` | Binary problem sensors; nonzero means active. |
| Publisher diagnostics | `delay`, `ptr`, `status`, `usUnits` | Raw numeric values without a unit; 0 decimals. |

Source units are identified by topic suffixes and used for parsing. New stations default to Home Assistant's system units: metric uses °C, m, hPa, mm, mm/h, and m/s; US customary uses °F, ft, inHg, in, in/h, and mph. Unit choices are stored per station, so changing Home Assistant's system units does not change existing stations. Fields whose topic names do not identify their units are kept raw and have no unit assigned. Wind compass labels are localized in Catalan, Spanish, or English according to Home Assistant's configured language; 0° and 360° mean north.

The complete mapping and project requirements are also recorded in [REQUIREMENTS_TEMPLATE.md](REQUIREMENTS_TEMPLATE.md).

Forecast-related codes are passed through as numeric values rather than interpreted. Their exact meanings depend on the station's forecast implementation; the [WeeWX Vantage driver](https://github.com/weewx/weewx/blob/master/src/weewx/drivers/vantage.py) identifies the source fields but does not provide a user-facing code legend here.

## Languages

Configuration and entity names are available in Catalan, Spanish, and English. Entity IDs use English observation keys regardless of the configured language. Sunrise and sunset are displayed as **Ortus** and **Ocàs** in Catalan, **Orto** and **Ocaso** in Spanish, and **Sunrise** and **Sunset** in English. Compass direction labels follow Home Assistant's configured language.

## License

GNU General Public License v3.0. See [LICENSE](LICENSE).

# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [v1.0.0] - 2026-12-02

### Changed

- Bumped the release version to improve discoverability in GitHub Releases and Home Assistant. This release carries forward the ZHA device and entity selectors and automation compatibility from v0.4.3.

## [v0.4.3] - 2026-12-02

### Fixed

- The `reinterview_device` action now lets users select a ZHA device or one of its entities directly in Home Assistant. Existing automations that pass the monitor as the target and a ZHA `device_id` in the action data still work.

## [v0.4.2] - 2026-11-11

### Fixed
- Prevented bulk and targeted recovery actions from aborting automations with an unexpected `ValueError` when a device remains unavailable after all recovery attempts. These results are now logged as warnings; existing recovery failure events remain available.
- Refresh availability after bulk recovery and clear stale results when there are no unavailable ZHA devices to process.

### Added
- Added a persistent notification per ZHA device when all configured recovery attempts are exhausted (three total attempts by default). Repeated failures update the same notification; a later successful recovery action dismisses it.
- Added the `last_rediscover_failures` sensor attribute to expose failure descriptions from the latest recovery action alongside successfully recovered devices.

## [v0.4.1] - 2026-11-09

### Changed
- Added the wireless-protocol category and service integration type used by the Home Assistant 2026.11 Marketplace.

## [v0.4.0] - 2026-11-05

### Added
- Added the `zigbee_devices_monitor_device_activity` event. It fires once per unavailability episode when ZHA reports a newer `last_seen` value for the device, exposing its device ID, name, IEEE address, entity IDs, last-seen time, and unavailability start time.
- Added the targeted `zigbee_devices_monitor.reinterview_device` entity action so automations can re-interview the exact device reported by the activity event, even if it has already left the unavailable list.
- Added `zigbee_devices_monitor_device_recovered` and `zigbee_devices_monitor_device_recovery_failed` result events.
- Added configurable recovery verification timeouts and a separate delay between devices when processing multiple unavailable devices.

### Changed
- Replaced the former synthetic zigpy `handle_join` call with ZHA's full `async_reinterview_device` flow. Successful recovery now requires at least one enabled entity to return to a state other than `unavailable` or `unknown`.
- `rediscover_unavailable` now performs sequential full re-interviews, verifies recovery, and pauses for five seconds between devices by default.

### Fixed
- Replaced deprecated `DeviceEntry.config_entries` access with the singular `DeviceEntry.config_entry_id` required by current Home Assistant releases.

## [v0.3.1] - 2026-10-24

### Fixed
- Fixed periodic availability scans failing with `AttributeError: 'str' object has no attribute 'disabled_by'` by iterating entity registry values instead of entity IDs. Disabled entities remain excluded from monitoring.

## [v0.3.0] - 2026-10-08

### Changed
- Migrated the configuration flow and `rediscover_unavailable` entity action schemas from Voluptuous to direct Probatio validation.
- Raised the minimum supported Home Assistant version to 2026.9.0, where Probatio became Home Assistant's validation engine.
- Replaced the Voluptuous development dependency with Probatio 0.13.0 and updated type-checker configuration accordingly.

## [v0.2.3] - 2026-09-22

### Fixed
- Updated device and entity registry iteration to use Home Assistant's supported iterable API, avoiding deprecated mapping access that will be removed in Home Assistant 2027.9.0.

## [v0.2.2] - 2026-06-22

### Added
- New `excluded_devices` option in both the initial configuration and the reconfiguration (options flow) that allows selecting one or more Zigbee devices to exclude from monitoring.
- Excluded device IDs are exposed as an `excluded_device_ids` attribute on the binary sensor.

### Fixed
- 500 Internal Server Error ("Server got itself in trouble") that occurred when opening the reconfiguration (options) flow. The root cause was passing `config_entry` to the `OptionsFlow` constructor, which is no longer accepted in recent Home Assistant versions.

## [v0.2.1] - 2026-06-03

### Changed
- The `rediscover_unavailable` action now records each successfully rediscovered device in Home Assistant history/logbook.
- Rediscover action updates the monitor entity with `last_rediscovered_devices` and `last_rediscover_message` to improve automation trace visibility.
- README was reorganized with a cleaner, consistent style and updated action/attribute documentation.

## [v0.2.0] - 2026-06-03

### Changed
- Migrated the main entity from a regular sensor to a `binary_sensor` with `device_class: problem`.
- Binary sensor state is now `off`/`on` (instead of `ok`/`warning`) while preserving the unavailable device attributes.
- Added `unavailable_device_ids` and `unavailable_device_ieee` attributes to expose rediscovery inputs directly from the monitor entity.

### Added
- New entity action `zigbee_devices_monitor.rediscover_unavailable` to rediscover unavailable ZHA devices using the monitor attributes as input.
- Rediscovery retries are configurable per action call with ZHA Toolkit-aligned defaults (`tries: 3`, `delay: 0.1` seconds).
- When multiple devices are unavailable, rediscovery is executed sequentially (one device at a time).

## [v0.1.2] - 2026-06-03

### Changed
- Replaced manual `zigbee_domain` configuration with automatic detection of installed Zigbee integrations (ZHA and/or Zigbee2MQTT).
- Monitoring now operates at the **device level** instead of the entity level: a Zigbee device is considered offline when all of its non-disabled entities report `unavailable` or `unknown` state.
- The `unavailable_devices` sensor attribute now lists **device names** (human-readable) instead of raw entity IDs.
- The `zigbee_domain` attribute is replaced by `detected_integrations`, listing every Zigbee integration domain found in the current HA instance.

### Removed
- `zigbee_domain` configuration option (no longer needed — integration is auto-detected).

## [v0.1.1] - 2026-06-02

### Fixed
- Added `iot_class: local_polling` to `manifest.json` to satisfy Home Assistant manifest validation.
- Added `CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)` in `__init__.py` to satisfy Home Assistant config schema validation for integrations implementing `async_setup`.
- Added `issue_tracker` in `manifest.json` to improve manifest completeness for validation tools.

## [v0.1.0] - 2026-06-02

### Added
- Initial release of **Zigbee Devices Monitor**.
- UI config flow (`config_flow`) for first-time setup.
- Options flow support to reconfigure the integration from Home Assistant UI.
- Warning sensor with `ok`/`warning` states to monitor Zigbee availability.
- Configurable `name`, `zigbee_domain`, `unavailable_timeout`, and `scan_interval`.
- CI workflows (`ci.yaml`, `validate.yml`) with Ruff, mypy, and validation checks.

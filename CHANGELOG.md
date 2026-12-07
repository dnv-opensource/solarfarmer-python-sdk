# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.9.0] - 2026-12-07

### Added

- Support for Python 3.14 and 3.15. Both are added to the CI test matrix and the package classifiers.
- `PVSystem.power_binning` overrides the `power_binning_effect` of the module's `PanFileSupplements`
  (per unit, range [-0.1, 0.1], validated on construction and assignment). When `None` (default), no
  override is written and the value is inferred from the PAN file. It is listed by `PVSystem.describe(verbose=True)`.
- `QuadDouble.width`, `depth`, `front_normal`, `tilt` and `azimuth` report how a rack's corners will be
  interpreted.
- `PVPlant` and `Racks` issue one `RackOrientationWarning` listing any racks whose front face points
  below the horizon, or whose quad has no area. A rack facing below the horizon almost always has its
  corners in the reverse order, which passes validation but gives badly wrong energy. The check is one
  pass over all racks, so large layouts stay fast and get a single warning rather than one per rack.
- `TSV_COLUMNS` documents four new optional per-unit weather columns: `SpectralFactor` (0.1 to 2, overrides
  the spectral factor model), `BifacialShadeFactor` (0 to 1), `TransmissionFactor` (0 to 1) and
  `BifacialMismatchFactor` (-1 to 1, negative values are a gain). Each accepts PascalCase, camelCase,
  lowercase and snake_case aliases, with or without the word "Factor". These columns make SunSolve
  weather data compatible with SolarFarmer: SunSolve to SolarFarmer.
- `from_dataframe()` (and so `from_pvlib()` and `from_solcast()`) now also renames columns that match a
  `TSV_COLUMNS` alias, such as `Glob`, `Temp` or `spectral_factor`, to the canonical SolarFarmer name.
  An alias column is left unchanged if the canonical name is already present. An explicit `column_map`
  is applied first.
- `InverterInput.mppt_index` (API `mpptIndex`) is the optional zero-based index of the MPPT an input is
  connected to. Inputs of the same inverter that share an index are treated as a single MPPT, which allows
  strings with different module specifications (mixed modules) on the same MPPT.

### Changed

- `TSV_COLUMNS["missing_value_sentinel"]` is now the tuple `(9999, -9999)` instead of the integer `9999`,
  as both `9999` and `-9999` mark a missing value in TSV weather files.
- The RCL documentation, examples and tests now use `take` instead of `top` as the page-size argument of
  `sf.rcl.list_modules()` and `sf.rcl.list_inverters()`. `top` is deprecated; replace `top=N` with
  `take=N`. `PVSystem.set_module_from_rcl()` and `PVSystem.set_inverter_from_rcl()` now call the catalog
  with `take`.

### Fixed

- `from_solcast()` now accepts Solcast `period_end` timestamps in the legacy form
  (`2025-04-16T06:00:00.0000000Z`) or with an explicit UTC offset (`2025-04-16T14:00:00+01:30`), and a
  string index as well as a `DatetimeIndex`. This aligns with upcoming changes in Solcast's API.
- The `QuadDouble` and `Rack` docstrings now document the corner order: P1 at the low corner, P1→P2 up
  the slope and P1→P4 along the row (SW-low, NW-high, NE-high, SE-low for a south-facing rack), with x
  east, y north and z up. The rack fixtures in `tests/test_models/test_composition.py` used the reverse
  order and have been corrected.
- `QuadDouble` and `ModuleIndexRange` now document where modules sit on a rack: index `x` counts along
  the row from the P1 end, `y` counts rows up the slope, and the frame widths and module spacing set
  each module's position. A range with `start_x > end_x` covers the same modules as the ascending one.
- `__released__` now reports the release date of installed wheels instead of `"unreleased"` or the tag
  date of whichever git repository the user's working directory belonged to. It is also exposed at the
  package top level, like `solarfarmer.__version__`; previously `import solarfarmer as sf; sf.__released__`
  raised `AttributeError`.

## [0.8.0] - 2026-10-28

### Added

- `PVSystem` enum inputs (`mounting`, `module_orientation`, `inverter_type`) accept case-insensitive strings, at construction and on assignment.
- `PVSystem.terrain_azimuth` and `PVSystem.terrain_slope` set the terrain orientation of all layouts
  (default `0.0`). They are ignored for flush-mount fixed-tilt systems.
- `PVSystem.with_defaults_applied()` returns a copy with all unset derived inputs resolved.
- `PVSystem.tracking_algorithm` selects the tracker rotation algorithm (`StandardBacktracking` (default),
  `SlopeAwareBacktracking` or `SunTracking`, case-insensitive). The generated `TrackerSystem` now sets
  `tracker_algorithm` instead of the deprecated `is_backtracking`/`use_slope_aware_backtracking`.

### Changed

- Derived `PVSystem` inputs (`mounting_height`, ohmic losses, bifacial parameters, transformer losses) are now  resolved when the payload is built; they read as `None` until set explicitly. Use `describe()` or `with_defaults_applied()` to see effective values.
- `PVSystem.payload` is now an output-only snapshot (JSON string) and is no longer read back; it is omitted
  from `to_file()` output.
- Building a payload no longer overwrites the plant's `dc_capacity_MW`, `ac_capacity_MW` or `gcr`.
- `Layout.terrain_azimuth` is now validated to [-360, 360] and `Layout.terrain_slope` to [-90, 90].

### Fixed

- Payloads built after changing `mounting`, `bifacial`, `inverter_type` or `transformer_stages` now use the
  corresponding derived defaults. Previously they were silently ignored, e.g. bifacial losses stayed 0
  after `plant.bifacial = True`; results from workflows that assign these after construction will change.
- A stale cached payload could be sent after editing a plant (including via `make_copy()`).
- `PVSystem.set_inverter_from_rcl()` no longer multiplies the inverter efficiency by 100 in the
  "Narrow your search" message (e.g. `eff=9860.0%` is now `eff=98.6%`).
- `PVSystem.payload_to_file()` now writes indented JSON instead of a single compact line, and keeps
  non-ASCII characters (e.g. in module or inverter file names) instead of escaping them as `\uXXXX`.
- `solarfarmer.__version__` no longer returns `"unknown"` for pip-installed packages; it now reads the
  metadata of the `dnv-solarfarmer` distribution.

### Removed

- Support for Python 3.10 has been dropped.

### Security

- Updated `requests` to version 2.34.2 or later and added `certifi>=2026.10.19` following [PYSEC-2026-4320](https://osv.dev/vulnerability/PYSEC-2026-4320).

## [0.7.0] - 2026-10-07

### Added

- Renewable Component Library (RCL) integration via `solarfarmer.rcl`:
	`list_modules()`, `list_inverters()`, `download_file()`, and
	`get_rate_limit_status()`.
- RCL catalog typing and generated wire models, including public filter/field
	types and response item `TypedDict`s.
- `RCLRateLimitInfo` helper type with reset time and usage metrics.
- `PVSystem` integration methods:
	`set_module_from_rcl()` and `set_inverter_from_rcl()` for catalog search,
	download, and assignment of PAN/OND files.
- New RCL documentation and examples:
	`docs/getting-started/rcl-component-library.md` and
	`docs/notebooks/Example_RCL_Catalog.ipynb`.

### Changed

- SDK documentation and navigation updated to include RCL workflows and API
	reference.

### Fixed

- Flush-mount `PVSystem` tilt handling now preserves `plant.tilt` in mounting
	specifications instead of forcing `0.0`, aligning flush-mount behaviour with
	user-provided fixed-tilt inputs.

## [0.6.0] - 2026-09-24

### Added

- `PVSystem.tracker_max_rotation_angle` — dedicated field for the maximum tracker rotation angle in degrees (default 60°). Only applies when `mounting='Tracker'`. Replaces the previous (confusing) use of `PVSystem.tilt` for this purpose.
- Pydantic models for the 3D API data model: `Rack`, `Racks`, `Tracker` (3D), `Trackers`, `InverterInput`, `ModuleString`, `SimpleTerrain`, `ShadingObjects`, and supporting geometry types (`QuadDouble`, `Vector3Double`, `IndexedObject3D`, `ModuleIndexRange`, `MiniSimpleTerrainDto`, `TerrainRowDto`, `TerrainRowStartEndColumnsDto`). These enable full composition of 3D plant layouts, including power optimizer support via `InverterInput`.
- `PVSystem.recalculate_modeling_correction_factor` field to control whether the modeling correction factor is recalculated during energy yield assessment (default `True`).
- `from_solcast` added to the Weather Utilities section of the API reference documentation.
- `TrackerAlgorithm` enum to define custom rotation strategies for tracker systems, enabling flexible rotation calculation methods beyond predefined algorithms.
- `TrackersConditionsDataset` class with Protobuf serialization support for storing and transmitting tracker rotation conditions and custom rotation data.
- `TrackerRotationID` field in the `Layout` class to support custom tracker rotation workflows.
- `dc_ohmic_connector_loss` and related DC loss resistance fields in the `Layout` class for detailed power loss modeling in tracker systems.
- CSV export functionality for tracker-specific results, providing detailed rotation and performance data for each tracker row.
- `custom_rotations` module for importing custom tracker rotation schedules from CSV files with functions `from_csv()`, `from_csv_folder()`, and `csv_to_protobuf()` to load and validate rotation data.
- Public API exports: `from_custom_rotations_csv()` and `custom_rotations_csv_to_protobuf()` for programmatic CSV rotation ingestion.
- Utilities for validating the compatibility of custom rotations and plant layout: tracker rotation IDs, checking time resolution compatibility, and verifying weather data coverage for rotation periods.

### Changed

- `PVSystem.tilt` is now fixed-tilt only. For tracker systems, set `tracker_max_rotation_angle` instead. Previously, `tilt` was silently used as the tracker rotation bound, which caused confusion.

### Fixed

- Documentation examples corrected: GCR spacing value for tracker systems in quick-start example now consistently use 0.35.
- Documentation clarified: albedo parameter in workflow-2 now shows explicit list format `[0.2] * 12` for clarity.
- API error message updated to reference latest supported API version (v7) in validation documentation.

## [0.5.0] - 2026-06-29

### Changed

- `PVSystem.lid_loss` default changed from `0.0` to `None`. When `None`, the LIDLoss value is read from the PAN file. If you relied on the old default to override the PAN file, set `plant.lid_loss = 0.0` explicitly.

### Fixed

- `PVSystem.lid_loss` now correctly overrides the PAN file's `LIDLoss` value when explicitly set (previously the PAN file always took precedence).

## [0.4.0] - 2026-06-08

### Added

- `POA` (Plane of Array irradiance) as an optional column in the TSV meteorological file format. Either `GHI` or `POA` must now be provided; `GHI` is no longer strictly required. The `from_pvlib()` converter now maps pvlib columns `poa` and `gti` to the `POA` column.
- `plant_unavailability` and `grid_unavailability` fields to `PVSystem`, allowing availability losses to be specified as per-unit fractions (default `0.0`). These map to `system_availability_loss` and `grid_availability_loss` in the API calculation options.

### Fixed

- Missing SolarFarmer API step in the workflow-1 and workflow-2 documentation flowcharts.

## [0.3.0] - 2026-05-07

### Added

- `sf.from_solcast()`, `sf.from_pvlib()`, and `sf.from_dataframe()` converters to transform solar resource data from Solcast, pvlib and pandas DataFrames into SolarFarmer's TSV meteorological format.
- `PVSystem.print_design_summary` flag to control whether the design summary is printed when producing the API payload from the PVSystem class.
- Exposed the bifacial performance ratio in the performance summary returned after running energy calculations.

### Fixed

- Removed the `Content-Type` HTML header from API client, as it is handled by the `requests` library, resolving failures in Google Colab and other shared environments.

## [0.2.0] - 2026-04-28

- Initial release of the SolarFarmer Python SDK.

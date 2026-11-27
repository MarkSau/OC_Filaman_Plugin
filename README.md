# OC FilaMan Plugin

OpenCreator plugin packaging the GPLv3 FilaMan Moonraker component. It tracks
spools per extruder, reports filament consumption to FilaMan and exposes the
FilaMan and Spoolman-compatible Moonraker APIs.

The component runs inside Moonraker; no OpenCreator core modification or
Klippy extra is required. See [architecture](docs/architecture.md),
[migration](docs/migration.md) and [API](docs/api.md).

## Requirements

- OpenCreator with `oc-plugin`, and Moonraker using Python 3.11 or newer.
- A reachable FilaMan server and, if required, its user API key.
- No other component registering the same FilaMan or Spoolman endpoints.
- Access to this private Git repository from the machine running `oc-plugin`.
  An unauthenticated printer cannot clone a private GitHub repository.

On a tunneled printer, install the plugin on the SBC running Moonraker.

## Installation

1. Install the plugin on the Moonraker host using a Git URL that host can
   authenticate to:

   ```sh
   oc-plugin install https://github.com/MarkSau/OC_Filaman_Plugin.git
   ```

2. Add `[oc_filaman]` to the host's `moonraker.conf`. Do not edit
   `plugins/moonraker/oc_filaman.conf`: `oc-plugin sync` replaces it.

   ```ini
   [oc_filaman]
   server: http://filaman-host:8000
   api_key: {secrets.filaman.api_key}
   ```

3. Configure Moonraker's `[secrets]` section and put the key in
   `moonraker.secrets` under `[filaman]` as `api_key`. Restrict access to that
   file. The key is a FilaMan user API key, not a device token.
4. Restart Moonraker. Check `GET /server/filaman/status` and `moonraker.log`.

The plugin manager does not put credentials in the generated config. The
component is intentionally not loaded until the user adds its section.

### Options

| Option | Default | Purpose |
| --- | --- | --- |
| `server` | required | FilaMan base URL; accepts a Moonraker secrets template |
| `api_key` | unset | FilaMan user API key; accepts a secrets template |
| `sync_rate` | `5` | Consumption reporting interval, in seconds |
| `default_density_g_cm3` | `1.24` | Fallback filament density |
| `default_diameter_mm` | `1.75` | Fallback filament diameter |
| `track_filament_sensors` | `True` | Discover and track extruder sensors |
| `clear_spool_on_runout` | `True` | Clear the assignment after confirmed runout |
| `runout_debounce` | `1.0` | Runout confirmation delay, in seconds |
| `filament_sensors` | automatic | Multiline `extruder = sensor` overrides |
| `respond_to_filament_requests` | `True` | Respond to supported printer filament requests |
| `repush_on_startup` | `True` | Repush assigned spool metadata on Klippy ready |
| `repush_delay` | `10.0` | Startup repush delay, in seconds |

These are Moonraker configuration options, read at component startup; restart
Moonraker after changing them. For the sensor mapping rules and printer-specific
details see the [upstream documentation](https://github.com/Fire-Devils/FilaMan-Moonraker-Komponente).

The separate FilaMan backend driver is not included. Pending spool assignment,
tray-slot management and AFC, Happy Hare and Qidi Box discovery from that
driver are not implemented by this plugin.

## API examples

```sh
curl http://printer:7125/server/filaman/status
curl -X POST 'http://printer:7125/server/filaman/spool_id?extruder=extruder1&spool_id=42'
curl http://printer:7125/server/filaman/spool_ids
```

Use the authentication required by your Moonraker installation. Omitting the
extruder selects the active toolhead.

## Upgrade

Run `oc-plugin update oc_filaman` on the Moonraker host. On SBC installations,
run `oc-plugin sync` after an update made through Fluidd or Mainsail. Settings
in `moonraker.conf` and `moonraker.secrets` remain user-owned.

## Uninstallation

Remove the `[oc_filaman]` section from `moonraker.conf` **before** running
`oc-plugin remove oc_filaman`, so the restart does not try to load a removed
component. Remove the FilaMan secrets only if no other service needs them.
To disable the plugin, remove the section first for the same reason.

## Troubleshooting

- **Moonraker cannot start:** check that `[oc_filaman]` has a valid `server`,
  secrets resolve and no FilaMan or Spoolman component duplicates its endpoints.
- **Not connected:** check the FilaMan URL, network and user API key; inspect
  `last_error` in `/server/filaman/status`.
- **Missing sensor:** inspect `filament_sensors` in status and use the explicit
  mapping when automatic discovery cannot unambiguously map a sensor.
- **Private repository clone fails:** configure Git authentication on the host
  or use a repository URL that the host is authorized to access.

## License

GPL-3.0; see [LICENSE](LICENSE). The component is adapted from
[Fire-Devils/FilaMan-Moonraker-Komponente](https://github.com/Fire-Devils/FilaMan-Moonraker-Komponente).

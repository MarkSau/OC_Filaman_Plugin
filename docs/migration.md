# Migration mapping

## Scope and sources

This port is based on the Moonraker component in
[FilaMan-Moonraker-Komponente](https://github.com/Fire-Devils/FilaMan-Moonraker-Komponente)
at commit `669a0ca33232d17b5f423c7d072b8b72fc7797ca`. Its Python file states
that it may be distributed under GPLv3. The separate FilaMan backend driver is
out of scope.

OpenCreator's [plugin specification](https://github.com/FlashForge-C5-Modding-Group/OpenCreator/blob/main/docs/plugins.md)
and [example plugin](https://github.com/FlashForge-C5-Modding-Group/OpenCreator-Plugin-Example)
define the manifest and the Moonraker component and configuration integration.
The plugin manager links component files and regenerates its Moonraker config
on sync. It does not preserve edits to the generated config.

| Original FilaMan | OpenCreator target |
| --- | --- |
| `filaman.py`, Moonraker component | `moonraker/oc_filaman.py`, linked into Moonraker by the plugin manager |
| `[filaman]` Moonraker section | User-owned `[oc_filaman]` section, outside the generated plugin config |
| `/server/filaman/*` and `/server/spoolman/*` | Preserve the same Moonraker endpoints and response contracts |
| Moonraker database and per-extruder spool state | Retain the original database keys and state handling |
| Klippy subscriptions and filament sensors | Retain automatic extruder and sensor discovery and runout handling |
| Extrusion and spool consumption reports | Retain FilaMan HTTP integration and retry behavior |
| `filament_detect` support | Retain printer-specific detection and repush handling |
| Klippy extras and macros | None required by the Moonraker component |
| FilaMan backend driver, pending assignments, tray slots and AFC, Happy Hare or Qidi Box discovery | Outside the agreed component-only scope |

The component cannot share its endpoint names with a second installed FilaMan
or Spoolman component. It requires a reachable FilaMan server and configured
credentials where that server requires authentication.

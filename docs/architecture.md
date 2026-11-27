# Architecture

`oc-plugin` links `moonraker/oc_filaman.py` into Moonraker's components
directory. A user-owned `[oc_filaman]` section loads it. Its configuration
is read when Moonraker starts. The plugin manager's generated configuration
contains no user settings and is overwritten on sync.

## Components and classes

`load_component` constructs `FilaManManager`. It owns the endpoint handlers,
Klippy subscriptions, per-extruder assignments, sensor states, timers and
FilaMan HTTP requests. It uses Moonraker's event loop, database, history,
HTTP client and Klippy API. There is no Klippy extra.

## Data flow

1. Moonraker loads saved spool IDs and discovers extruders and filament sensors
   after Klippy becomes ready.
2. The spool endpoint updates the selected extruder's assignment in the
   Moonraker database and emits FilaMan and Spoolman notifications.
3. Toolhead position changes accumulate extrusion per spool. The component
   fetches filament metadata, converts length to weight and submits
   consumption to FilaMan. Failed reports are retried.
4. Confirmed sensor runout may clear an assignment. A printer exposing
   `filament_detect` may receive spool metadata on assignment, request or
   startup repush; printers without that object are not sent those requests.

Endpoints and remote methods are documented in [api.md](api.md). Pending
reports are unsent consumption, not the backend driver's pending spool
assignments. Tray slots and MMU driver functionality are outside this port.

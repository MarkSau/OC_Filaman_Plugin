# API

The component registers both `/server/filaman` and `/server/spoolman`
prefixes. Normal Moonraker authentication and authorization apply.

| Method | Path under either prefix | Purpose |
| --- | --- | --- |
| GET, POST | `/spool_id` | Read or set a spool for the active or specified extruder |
| GET | `/spool_ids` | Read the per-extruder spool map |
| GET | `/status` | Connection, assignments, presence and pending reports |
| POST | `/proxy` | Proxy a request to FilaMan, including legacy path mapping |
| POST | `/repush` | Repush assigned spool metadata to a supported printer |

For `/spool_id`, POST accepts integer `spool_id` and optional `extruder`.
Omitting `spool_id` clears the assignment. GET optionally selects an
`extruder`. The response also contains `extruder_spools`.

`/proxy` accepts `request_method`, `path`, optional `query`, optional `body`
and optional `use_v2_response`. Consult the upstream component for its exact
Spoolman compatibility mapping.

Klippy can call the remote methods `filaman_set_active_spool` and
`spoolman_set_active_spool` with `spool_id`. Both target the active extruder.
Notifications include `filaman:active_spool_set`,
`filaman:extruder_spools_changed`, `filaman:filament_presence_changed`,
`filaman:filaman_status_changed`, `spoolman:active_spool_set` and
`spoolman:spoolman_status_changed`.

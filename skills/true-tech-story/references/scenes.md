# Scenes

Every shot: `scene`, `vo` (its words). `time_shots.py` fills in `dur` and `words`.

Options for any shot:

- `title`: `["ONE SLOW LOGIN", "EXPOSED A TRAP"]`, big text at the top; the second line is yellow
- `tags`: `[{"text": "JIA TAN", "at": [0, 1.9, 1.2], "t": 0.8, "dy": -70, "size": 74}]`, a paper label at a 3D point from second `t`
- `counter`: `{"from": 0, "to": 10, "decimals": 1, "label": "CVE-2024-3094", "prefix": "", "suffix": ""}`
- `redWords`: `["BACK", "DOOR"]`, caption words in red
- `fadeIn`, `fadeOut`: seconds
- `cam0`, `cam1`: camera start and end `[x, y, z]`, on `desk`, `servers`, `stack`, `vault` and `boxes`

## Tech scenes

| Scene | Shows | Options |
|---|---|---|
| `desk` | someone at a computer that types | `lines`: `[["$ ssh server", 0, null, 88], ["still waiting", 1.5, "yellow"]]` = text, second, red or yellow, size. `view`: `"screen"` or `"face"` (use `face` for under 2 s). `man: false` |
| `clock` | a stopwatch, the extra time marked red | `from`, `to` (seconds, up to 1), `label` |
| `servers` | a server corridor | `mode`: `calm`, `door` (a hidden red door opens), `spread` (racks turn red), `heal` (they turn green) |
| `stack` | a tower standing on one small red block | `labels` bottom first, `build: true` (blocks drop in), `fall: 0.4` (it topples from that second), `look0`, `look1` |

## Crime scenes

| Scene | Shows | Options |
|---|---|---|
| `suspects` | black figures with a red edge | `positions` `[[x, 0, z]]`, `revealStart`, `revealGap`; name them with `tags` |
| `board` | cards and red string | `cards`: `[["FIRST PATCH\|OCT 2021", [x, y, 0.02], tilt]]`, any text, `\|` starts the red line. `path`: `[[x, y], ...]` camera stops. Put cards 1.5 or more apart |
| `cell` | a prison cell | `stamp`: `["NAME", "WHAT HAPPENED"]`, `man: false` for "never caught" |
| `city` | a night street | `stamp`: `["PLACE", "DATE"]` |
| `vault` | a corridor to a steel door | `man`, `guards`, `door`, `hat` |
| `boxes` | a wall of 160 steel boxes | `open`, `counter`: `"open"` or `"total"` |
| `diamonds` | diamonds and gold | `counter: true` counts to $100,000,000; `variant: "single"` |
| `pen`, `map` | a spy pen; a route from Antwerp to Brussels | the names are fixed in `engine.js`, change them there |

## A new scene

Add a function to `tech-scenes.js` that returns `{ sc, cam, update(lt, p), overlay(lt, p) }`. `lt` is seconds into the shot, `p` runs 0 to 1. Everything must follow from `lt` and `p`, never from the clock or `Math.random`, or frames will not match. Keep the subject in the top 60% of the frame: captions sit at 65%.

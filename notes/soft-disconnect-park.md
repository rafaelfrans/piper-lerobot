# Softer disconnect park

Updated on the Alienware Monday Dec 21, 2026, about 4:22 PM PT. No enable, home, connect, or arm motion was used to validate this edit.

## Problem

Disconnect park jolted and scraped coating. Rafael: **J6 (up-down wrist)** was folding too low into J2. Raising J6 to 45 fixed the jolt-down. A milder J2/J3 fold (-90/90) left the arm off the hardstops, so after torque-off it floated and fell onto the same J2 scrape spot.

## What changed

Installed plugin files (live import path):

- `/home/rafael/piper-arms/.venv/lib/python3.12/site-packages/lerobot_robot_piper/motors/tables.py`
- `/home/rafael/piper-arms/.venv/lib/python3.12/site-packages/lerobot_robot_piper/motors/piper_motors_bus.py`

Backups:

- `piper_motors_bus.py.bak-20261221-soft-park`
- `tables.py.bak-20261221-soft-park`

Connect still calls `parking()` with defaults → `INITIALIZE_POSITION` at speed 30.

Disconnect with torque disable parks to `DISCONNECT_PARK_POSITION` at `DISCONNECT_PARK_SPEED` (12), then disables.

### Old disconnect park (same as connect origin)

| joint | value |
|-------|------:|
| joint1 | 0 |
| joint2 | -100 |
| joint3 | 100 |
| joint4 | 0 |
| joint5 | 35 |
| joint6 | 0 |
| gripper | 0 |
| speed | 30 |

### New disconnect park only

| joint | value |
|-------|------:|
| joint1 | 0 |
| joint2 | -100 |
| joint3 | 100 |
| joint4 | 0 |
| joint5 | 20 |
| joint6 | 45 |
| gripper | 0 |
| speed | 12 |

J2/J3 seat on the same hardstops as connect home so the arm does not float after torque-off. J6 stays at 45 so the up-down wrist stays clear of J2. Connect home is unchanged (still J6 at 0, J5 at 35, speed 30).

## How to try it

Any normal rollout teardown: Ctrl+C, square-stop success, or duration end. Example:

```bash
/home/rafael/piper-arms/.venv/bin/python /home/rafael/piper-arms/roll_square_check/rollout_until_square.py
```

Watch that J2/J3 settle against the stops before torque-off, and that J6 stays clear of J2.

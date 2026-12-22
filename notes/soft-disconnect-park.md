# Softer disconnect park

Updated on the Alienware Monday Dec 21, 2026, about 4:18 PM PT. No enable, home, connect, or arm motion was used to test this.

## Problem

Disconnect park (Ctrl+C, success stop, or clean duration end) jolted and scraped coating. Rafael identified the contact as **J6 (up-down wrist) folding too low into J2**. Connect start-to-origin was fine and must stay unchanged.

## What changed

Installed plugin files (live import path):

- `/home/rafael/piper-arms/.venv/lib/python3.12/site-packages/lerobot_robot_piper/motors/tables.py`
- `/home/rafael/piper-arms/.venv/lib/python3.12/site-packages/lerobot_robot_piper/motors/piper_motors_bus.py`

Backups:

- `piper_motors_bus.py.bak-20261221-soft-park`
- `tables.py.bak-20261221-soft-park`

Connect still calls `parking()` with defaults → `INITIALIZE_POSITION` at speed 30.

Disconnect with torque disable now parks to `DISCONNECT_PARK_POSITION` at `DISCONNECT_PARK_SPEED` (12), then disables.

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
| joint2 | -90 |
| joint3 | 90 |
| joint4 | 0 |
| joint5 | 20 |
| joint6 | 45 |
| gripper | 0 |
| speed | 12 |

J6 is raised to 45 so the up-down wrist stays clear of J2. J2/J3 are slightly less tucked. Connect home is unchanged.

## How to try it

Any normal rollout teardown exercises it: Ctrl+C, square-stop success, or letting duration end. Example:

```bash
/home/rafael/piper-arms/.venv/bin/python /home/rafael/piper-arms/roll_square_check/rollout_until_square.py
```

Or the plain deploy command in `commands.md`. Watch disconnect park for J6-vs-J2 clearance. Connect home should still look like the old origin pose.

# Softer disconnect park and connect home J6

Updated on the Alienware Monday Dec 21, 2026, about 4:28 PM PT. No enable, home, connect, or arm motion was used to validate this edit.

## Problem

Disconnect park scraped when J6 (up-down wrist) folded into J2. Raising disconnect J6 to 45 fixed that. The next connect home still used J6 0, so start slammed J6 from 45 down to 0 and jolted again.

## What changed

Installed plugin files (live import path):

- `/home/rafael/piper-arms/.venv/lib/python3.12/site-packages/lerobot_robot_piper/motors/tables.py`
- `/home/rafael/piper-arms/.venv/lib/python3.12/site-packages/lerobot_robot_piper/motors/piper_motors_bus.py`

Backups (pre soft-park):

- `piper_motors_bus.py.bak-20261221-soft-park`
- `tables.py.bak-20261221-soft-park`

### Before soft park (both paths)

J1 0, J2 -100, J3 100, J4 0, J5 35, **J6 0**, gripper 0, speed 30.

### Connect home now (`INITIALIZE_POSITION`, speed 30)

| joint | value |
|-------|------:|
| joint1 | 0 |
| joint2 | -100 |
| joint3 | 100 |
| joint4 | 0 |
| joint5 | 35 |
| joint6 | **45** |
| gripper | 0 |

### Disconnect park now (`DISCONNECT_PARK_POSITION`, speed 12)

| joint | value |
|-------|------:|
| joint1 | 0 |
| joint2 | -100 |
| joint3 | 100 |
| joint4 | 0 |
| joint5 | 20 |
| joint6 | **45** |
| gripper | 0 |

J2/J3 stay on hardstops. J6 matches on connect and disconnect so start does not slam 45→0.

## How to try it

After can0 is healthy again, any connect (record or rollout) uses the new home. Teardown still uses the slower disconnect park. Example:

```bash
/home/rafael/piper-arms/.venv/bin/python /home/rafael/piper-arms/roll_square_check/rollout_until_square.py
```

Watch go-to-origin for J6 staying clear of J2, and disconnect for the same clearance after J2/J3 seat on the stops.

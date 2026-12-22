# Soft disconnect park — reverted J6

Updated on the Alienware Monday Dec 21, 2026, about 4:31 PM PT. No enable, home, connect, or arm motion for this edit.

## Outcome

Raising J6 to 45 caused start jolts and a brief `can0` ERROR-PASSIVE with a CAN send fail. Rafael approved reverting both poses to the original J6 0.

## Installed now

Files:

- `/home/rafael/piper-arms/.venv/lib/python3.12/site-packages/lerobot_robot_piper/motors/tables.py`
- `/home/rafael/piper-arms/.venv/lib/python3.12/site-packages/lerobot_robot_piper/motors/piper_motors_bus.py`

Backup from before soft-park experiments: `*.bak-20261221-soft-park`

### Connect home (`INITIALIZE_POSITION`, speed 30)

J1 0, J2 -100, J3 100, J4 0, J5 35, **J6 0**, gripper 0

### Disconnect park (`DISCONNECT_PARK_POSITION`, speed **12**)

Same joint targets as connect home (J6 0). The only remaining soft change is slower ModeCtrl on disconnect before `DisablePiper`.

## History (for context)

Disconnect scrape was J6 into J2. J6 45 on disconnect reduced the down-jolt but left the arm off hardstops when J2/J3 were softened; seating hardstops with J6 45 helped disconnect, then connect home at J6 0 slammed 45→0; matching both at 45 still jolted on start and upset the bus. Reverted.

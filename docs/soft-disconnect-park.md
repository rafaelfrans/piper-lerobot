# Disconnect skips park

Updated on the Alienware Monday Dec 21, 2026, about 4:35 PM PT. No enable, home, connect, or arm motion for this edit.

## Change

Follower/bus disconnect no longer parks. It only disables torque (`DisablePiper`) and closes the CAN port.

Connect home is unchanged: `INITIALIZE_POSITION` J2 -100, J3 100, J5 35, J6 0, speed 30 via `PiperFollower.connect()` → `bus.parking()`.

## Files

- `/home/rafael/piper-arms/.venv/lib/python3.12/site-packages/lerobot_robot_piper/motors/piper_motors_bus.py`
- Backup: `piper_motors_bus.py.bak-20261221-skip-disconnect-park`

`tables.py` still holds unused `DISCONNECT_PARK_*` values for import compatibility. Disconnect does not read them.

## Rollout teardown still moves first

Skipping disconnect park does not skip LeRobot’s default return-to-start. Teardown still interpolates to the pose captured at connect, then `robot.disconnect()` disables torque in place. If that return still jolts, the next approved change would be `--return_to_initial_position=false`, which was not applied here.

## After disconnect

Torque is off, so the follower is limp at whatever pose it had when disconnect ran. Support the arm.

The matching deploy and stop-on-pass commands are in [commands](commands.md).

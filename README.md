# PiPER-H & LeRobot Projects

This repository documents a running list of projects with a pair of AgileX PiPER-H arms running LeRobot. 

## Projects

| Project | What it is | Writeup |
| --- | --- | --- |
| Tape Push | Gripperless push of a tape roll into a designated end square | [Tape Push](projects/tape-push/README.md) |
| Pick-and-Place | In-progress Pick-and-Place task | [Pick-and-Place](projects/pick-and-place/README.md) | 

Currently, one project has been completed: the gripperless tape push. The current in-progress project is a pick-and-place task with the PiPER-H arms equipped with grippers.

## Docs and scripts

- [Commands](docs/commands.md): CAN bring-up, the CAN status window, record, train, and deploy. Finished push recordings and the fine-tuned push policy use `front` for the overhead C922 and `fisheye` for the wrist Arducam. An older checkpoint was trained on swapped labels.
- [Progress](docs/progress.md): CAN bring-up, the first push recordings, and the first ACT training.
- [Disconnect](docs/soft-disconnect-park.md): follower disconnect disables torque and skips parking.
- [CAN status window](scripts/can_status_window.py): read-only check of `can0` and `can1`.

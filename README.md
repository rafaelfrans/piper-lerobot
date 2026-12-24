# PiPER-H LeRobot

This repository documents a pair of AgileX PiPER-H arms running LeRobot. One arm is the leader. A person moves it. The other arm is the follower and copies that motion. Cameras record what the follower sees and does.

Recording, training, and deploy run on the Alienware. Datasets, camera videos, and training checkpoints stay on that machine. This repo holds the project writeups, command notes, and a small helper script.

## Projects

| Project | What it is | Writeup |
| --- | --- | --- |
| Tape push | Gripperless push of a tape roll into a blue tape square | [Tape push](projects/tape-push/README.md) |

The first demo is that gripperless push. Later work will add grippers, after the adapter flange is printed, and try pi policies, including pi0 and pi1.

## How the loop works

1. Record. Move the leader through the task. LeRobot saves the follower joint positions, the leader commands, and the camera frames.
2. Train. ACT learns from those recordings on the local GPU.
3. Deploy. The trained policy drives the follower from camera images and joint positions, without a person moving the leader.

## Docs and scripts

- [Commands](docs/commands.md): CAN bring-up, the CAN status window, record, train, and deploy. Finished push recordings and the fine-tuned push policy use `front` for the overhead C922 and `fisheye` for the wrist Arducam. An older checkpoint was trained on swapped labels.
- [Progress](docs/progress.md): CAN bring-up, the first push recordings, and the first ACT training.
- [Disconnect](docs/soft-disconnect-park.md): follower disconnect disables torque and skips parking.
- [CAN status window](scripts/can_status_window.py): read-only check of `can0` and `can1`.

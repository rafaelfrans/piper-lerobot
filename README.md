# PiPER LeRobot

This project teaches a pair of AgileX PiPER arms to do a tabletop task with LeRobot. One arm is the leader. A person moves it. The other arm is the follower and copies that motion. Cameras record what the follower sees and does.

The first demo is a gripperless push. The follower pushes a tape roll into a blue tape square. That push task is stopped. Later work will add grippers, after the adapter flange is printed, and try pi policies, including pi0 and pi1.

## How the loop works

1. Record. Move the leader through the task. LeRobot saves the follower joint positions, the leader commands, and the camera frames.
2. Train. ACT learns from those recordings on the local GPU.
3. Deploy. The trained policy drives the follower from camera images and joint positions, without a person moving the leader.

## What stays local

Datasets, camera videos, and training checkpoints stay on the Alienware. They are large, and they are not stored in this repository. This repo holds the project description and short notes about the steps already done.

## Commands

[Commands](commands.md) lists the CAN, record, train, and deploy commands on this branch. The finished push recordings and the fine-tuned push policy use `front` for the overhead C922 and `fisheye` for the wrist Arducam. An older checkpoint was trained on swapped labels. Camera order, dataset counts, and the later deploy notes are in [Push task](notes/push-task.md).

## Notes

[Progress notes](notes/progress.md) cover CAN bring-up, the first push recordings, and the first ACT training.

[Push task](notes/push-task.md) covers the finished gripperless push: the 87-episode set, the overnight ACT run, the fine-tune, the deploy checks, and the start and disconnect fixes.

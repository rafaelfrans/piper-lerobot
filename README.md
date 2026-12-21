# PiPER LeRobot

This project teaches a pair of AgileX PiPER arms to do a tabletop task with LeRobot. One arm is the leader. A person moves it. The other arm is the follower and copies that motion. Cameras record what the follower sees and does.

The current demo is a push. A roll of tape starts in a blue square on the left and should finish in a blue square on the right. Later work will add grippers and try pi policies, including pi0 and pi1.

## How the loop works

1. Record. Move the leader through the task. LeRobot saves the follower joint positions, the leader commands, and the camera frames.
2. Train. ACT learns from those recordings on the local GPU.
3. Deploy. The trained policy drives the follower from camera images and joint positions, without a person moving the leader.

## What stays local

Datasets, camera videos, and training checkpoints stay on the Alienware. They are large, and they are not stored in this repository. This repo holds the project description and short notes about the steps already done.

## Commands

[Commands](commands.md) lists the CAN status window, and the current CAN, record, train, and deploy commands. New recordings use `front` for the overhead C922 and `fisheye` for the wrist Arducam, after the pre-record check. Deploy of the current model still uses the swapped camera order from most of the old training episodes: `front` is camera index 0, and `fisheye` is camera index 2.

## Notes

[Progress notes](notes/progress.md) cover CAN bring-up, recording the push demonstrations, and the finished ACT training. Deploy has not been run yet.

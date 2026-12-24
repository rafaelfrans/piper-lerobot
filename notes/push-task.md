# Push task

These notes cover the gripperless push task on the Alienware. They do not include login tokens, passwords, or other secrets. Datasets, videos, and checkpoints are not stored in this repository.

The push task is stopped. The next work is gripper pick and place, after the adapter flange is printed.

## Goal

Push a tape roll into a blue tape square, with no gripper, until the wrist flanges arrive.

The arms have no grippers yet. The follower wrist pushes the roll. A person moves the leader during recording. After training, the follower runs from camera images and joint positions.

## Stack

The stack is LeRobot, the WeGo PiPER plugin, and local ACT training. There is no ROS 2.

Each arm has its own SocketCAN bus at 1,000,000 bps. On this machine the follower is `can0` and the leader is `can1`. The two CAN lines are not wired together.

LeRobot 0.7.1 and the plugin run from `/home/rafael/piper-arms/.venv`. The plugin registers `piper_leader` and `piper_follower`.

## Cameras

The overhead Logitech C922 is `front`. The wrist Arducam is `fisheye`. Both cameras use `fourcc=MJPG`. Recording and the fine-tuned policy use `front` index 2 and `fisheye` index 0.

An older checkpoint, `piper_push15_act`, was trained on swapped labels. That older model is not the push policy described below.

## Data

The first usable set was 37 episodes, after two bad takes were left out of the original 39. Those 37 takes were relabeled so `front` is the overhead view and `fisheye` is the wrist view. Thirty new takes were then recorded with the same labels. Those two sets were merged into 67 episodes.

Twenty correction takes were recorded after that and merged with the 67. The final set is 87 episodes and 22,142 frames at 15 fps.

Local copies stay on the Alienware:

- 67-episode set: `/home/rafael/.cache/huggingface/lerobot/local/piper_push_combined_20261220`
- 87-episode set: `/home/rafael/.cache/huggingface/lerobot/local/piper_push_combined_20261221`

The 87-episode set includes both camera videos, `observation.images.front` and `observation.images.fisheye`.

The 87-episode set is a public Hugging Face dataset, including the camera videos: https://huggingface.co/datasets/rafaelfrans1/piper-push-combined-20261221

The uploaded `meta/info.json` reports 87 episodes and 22,142 frames at 15 fps. The local copies were left in place. Datasets and videos are not stored in this repository.

## Training

Overnight ACT training used the 67-episode set for 100,000 steps. It finished on December 21, 2026 at 3:02 AM PT, with a final loss of about 0.041. The checkpoint is kept locally at `/home/rafael/piper-arms/outputs/train/piper_push_combined_act/checkpoints/last`.

That model was fine-tuned on the 87-episode set for 20,000 steps. The fine-tune finished on December 21, 2026 at 1:50 PM PT, with a final loss of about 0.043. The checkpoint is kept locally at `/home/rafael/piper-arms/outputs/train/piper_push_combined_20261221_finetune/checkpoints/last`.

Checkpoints are not part of this repository.

## What worked

The fine-tuned policy pushed the roll into the square. It also corrected some misses to the side.

A square check on the overhead camera watched the `front` frame already captured by the rollout. After 3 frames with the roll inside the square, the check stopped the run.

## Failures and fixes

The leader bus can look silent while the arm is idle. In teaching mode the leader broadcasts while it moves, and it stops sending when it is still. A silent idle leader is not, by itself, a dead adapter.

Disconnect used to park the follower. That park jolted the wrist into the arm and scraped the coating. Disconnect was changed to disable torque and close the CAN port, without parking. After disconnect the follower is limp, so the arm needs support.

Every other start failed with CAN send error 100017. The start loop trusted `motion_status` and kept sending the home burst about every 0.1 s while that status said the pose was not reached. The repeated sends then failed on the host.

A later start could exit in 0.1 s because `motion_status` was already 0, while joint 5 was about 1 deg. The old home command asked for joint 5 at 22.75 deg. The start code checked the arrived flag. It did not check the joint angles.

A joint check was added after that. Joint 5, the up-down wrist joint, then stalled near 16.8 deg while home still asked for 22.75 deg. Joint 6 stayed near 15 deg. Rafael confirmed by hand that joint 5 is the up-down wrist joint, joint 4 is the spin, and joint 6 is hard to see without a gripper.

The demo starts did not match that home command. Across the 87 episodes, joint 5 never started within 2 deg of 22.75 deg, and 84 starts had joint 6 at 0 deg.

The start pose was changed to the typical demo start: joint 5 at 1.247 deg and joint 6 at 0 deg. Joint 2 and joint 3 stay at the hard stops. Rafael then ran 3 or more starts in a row successfully. Those starts finished with joint 5 near 1.25 deg and joint 6 at 0 deg.

## Where the start and disconnect changes live

This repository does not vendor the WeGo plugin. The start-pose change, the parking joint check, and the disconnect change that skips parking are in the installed plugin on the Alienware:

- `/home/rafael/piper-arms/.venv/lib/python3.12/site-packages/lerobot_robot_piper/motors/tables.py`
- `/home/rafael/piper-arms/.venv/lib/python3.12/site-packages/lerobot_robot_piper/motors/piper_motors_bus.py`

Connect still enables the follower and moves it to that start pose. Disconnect disables torque in place.

## Still open

The policy often over-pushes the roll past the square. The push task was stopped so the next work can be gripper pick and place, after the adapter flange is printed.

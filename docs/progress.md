# Progress notes

These notes cover the work already done on the Alienware. They do not include login tokens, passwords, or other secrets. Datasets and checkpoints stay on that machine.

## CAN bring-up

Each PiPER arm uses its own USB CAN adapter at 1 Mbit/s. The interfaces are SocketCAN `can0` and `can1`. Early checks on December 19, 2026 confirmed the adapters, brought the buses up, and read joint feedback without commanding motion.

The first leader-follower copy was not reliable. A CAN send with no wait failed as soon as the transmit queue was busy, and the follower did not track the leader. The installed software was later changed so a busy send waits briefly, a failed mode or joint command stops the run, and follower connect refuses to start unless the six motor enable bits are on.

On December 20 the two adapters were identified again. The later recordings used the follower on `can0` and the leader on `can1`. The copy-paste commands are in [commands](commands.md).

## Recording the push

LeRobot 0.7.1 recorded the task `Push the object` at 15 frames per second, with two camera views. The wide view was used to check that the tape moved from the left blue square to the right blue square.

The saved dataset first held 39 episodes. Episode 1 had no joint motion. In episode 2 the leader commands moved and the follower did not follow. Those two takes were left out. A separate filtered copy keeps the other 37 episodes, 8667 frames. The original 39-episode dataset was not deleted.

In the 37 usable takes, both the commanded joints and the follower joints move, and the wide frames show the tape starting on the left and ending on the right.

## ACT training

ACT training ran locally on the RTX 5070, using the 37-episode copy. It finished on December 20, 2026 at 5:55 PM PT, at step 100000, with a final loss of 0.037. The checkpoint is kept locally at `piper-arms/outputs/train/piper_push15_act/checkpoints/last`. Checkpoints are not part of this repository.

Later push-task training and deploy are in the [tape push writeup](../projects/tape-push/README.md). Disconnect now skips parking; that change is in [disconnect](soft-disconnect-park.md).

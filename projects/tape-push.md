# Tape Push

These notes cover my first demo, a simple push task. Goal: Autonomously push a tape roll into a blue tape square, with no gripper.

## Setup

- Leader arm `piper_leader` for teleoperation
- Follower arm `piper_follower` physically moves the tape roll & performs rollouts
- Blue tape forms the end square
- Logitech C922 overhead camera `front` records workspace
- Arducam wrist camera `fisheye` duct taped onto follower arm, records arm view
- Ubuntu Linux running on Alienware PC with Nvidia GeForce RTX 5070

## Stack

LeRobot 0.7.1, WeGo PiPER plugin, local ACT training, no ROS 2.

Each arm has its own SocketCAN bus at 1,000,000 bps; follower is `can0` and the leader is `can1`. The two CAN lines are not wired together.

## Project Log

v0: 
- started by setting up and fixing all the CAN and hardware/software issues that came with using the PiPER arms for the first time
- eventually got teleop to work

v1:
- collected 37 episodes
- roll starting in the same blue tape square and ending in the end square
- most episodes were direct pushes of the roll into the end square
- only a few clips of the tape going off course and the arm fixing it
- trained 100,000 steps
- rollout behavior:
  - the arm only tried to move in a roughly straight line toward the end square
  - issue: if it was slightly off and the tape went off course, it didn't do anything
  - issue: after its movement, it often went back and forth between its resting position and doing a "shadow push"

Teleoperated training demo:

![Teleoperated v1 training demo](/media/tape-push/push-v1-training.gif)

Autonomous rollout:

![v1 autonomous rollout](/media/tape-push/push-v1-rollout.gif)


v2: 
- fix: added 30 more demos (67 total), starting in different positions
- demonstrated the tape going off course and the arm pushing from a new direction to fix it
- trained another 100,000 steps
- rollout behavior:
  - win: was able to to course-correct on one side
  - issue: on the other side it just left it and went back and forth again
  - issue: arm got worse at directly pushing the roll into the square
    - perhaps started missing on purpose and then fixing, imitating the training dat
    - future solution: instead of data where it misses and fixes, just include more straight-line data
      from different points, including the areas close to the end square where the roll ends up on
      misses. 

v3:
- fix: added 20 more demos (87 total), with more examples of course-correction on the side it was bad on
- fix: added code that uses the overhead camera to check if the roll is fully inside the end square for
  long enough
  - signals the arm that the rollout is finished
  - stopped the shadow push if the roll was in the square, but if it missed, the rollout wasn't stopped
    and the arm kept going back and forth
- fine-tuned for 20,000 steps, final loss 0.043
- rollout behavior:
  - win: was now able to course-correct on both sides
  - win: showed the capability to course-correct multiple times if the tape did something funky
  - win: arm smoothly returned to its resting position and ended rollout if roll ended in the end square
  - issue: often over pushed the roll past the center of the square
    - future solution: more data of pushing the roll in from positions past the square, which was absent
      in the training data

Autonomous rollout:

![v3 autonomous rollout](/media/tape-push/push-v3-rollout.gif)

## Conclusion

This project brought stock PiPER-H arms out of the box and into a successsful autonomous push task. The final 87-demo dataset is available on HuggingFace at https://huggingface.co/datasets/rafaelfrans1/piper-push-combined-20261221.

Copy-paste commands are in [commands](../../docs/commands.md). Earlier CAN bring-up notes are in [progress](../../docs/progress.md). Disconnect behavior is in [disconnect](../../docs/soft-disconnect-park.md).

# Pick-and-Place

This page documents my second project, a simple pick-and-place demo using PiPER-H arms equipped with AgileX grippers

**Status:** Paused while working with AgileX support on follower arm J1/J3 firmware issue

## Setup
- wasn't shipped the adapter flanges needed to attach the grippers to the arms
- designed a custom version of agileX flange that includes a mount for the Arducam wrist camera: [wrist mount flange](../../hardware/wrist-mount-flange.step)
- 3D printed one standard adapter flange for the leader arm, one custom flange for the follower

## Project Log
- Immediately ran into issues with follower's Joint 6 turning on its own during teleop
  - another zeroing problem, zeroed the leader and follower J6 to proper position
- Grippers were not sending any readings
  - Gripper firmware was not compatible with arm firmware
    - Attempted to upgrade arm firmware, had issues while upgrading and J1 and J2 firmware were wiped
    - After working with AgileX support, J1 and J3 were abnormal and may need hardware replacement  

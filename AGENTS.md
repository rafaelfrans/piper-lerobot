# AGENTS.md

Guidance for coding agents working in this repo. The repo is mostly documentation for Rafael's two AgileX PiPER-H arms running LeRobot. Rafael writes the project writeups himself; keep edits to them small and factual.

## Safety

- Never enable motors, home, calibrate, connect a robot, or move either arm without Rafael confirming first. He needs eyes on the arms and a hand near power.
- `piper_follower` enables and homes the follower on connect. Any `lerobot-record`, `lerobot-rollout`, or square-stop run moves the arm.
- Follower disconnect disables torque without parking. The arm goes limp; support it. See [docs/soft-disconnect-park.md](docs/soft-disconnect-park.md).
- Do not flash firmware or change gripper IDs.

## Machine

- Alienware Aurora desktop, Ubuntu 24.04 LTS, NVIDIA GeForce RTX 5070 (driver 580+). Rafael connects over Remote-SSH from a Mac.
- Repo checkout: `/home/rafael/piper-lerobot`.
- Python venv: `/home/rafael/piper-arms/.venv` (Python 3.12). Use `/home/rafael/piper-arms/.venv/bin/python`. Do not recreate or reinstall this venv: it holds local edits to the WeGo plugin (below) that are not in git.
- No ROS 2 or MoveIt.

## Software versions

| Package | Version |
| --- | --- |
| LeRobot | 0.7.1 |
| `lerobot_robot_wego_piper` (imports as `lerobot_robot_piper`) | 0.3.1, registers `piper_leader` and `piper_follower` |
| `piper_sdk` | 0.6.2, exports `C_PiperInterface_V2` only (no V3) |

Local plugin edits (start pose, parking joint check, disconnect without park) live in the venv, not in this repo:

- `/home/rafael/piper-arms/.venv/lib/python3.12/site-packages/lerobot_robot_piper/motors/tables.py`
- `/home/rafael/piper-arms/.venv/lib/python3.12/site-packages/lerobot_robot_piper/motors/piper_motors_bus.py`

Do not overwrite them, and do not `pip install --upgrade` the plugin without saving them first.

## Arms and CAN

- Two PiPER-H 6-DoF arms: leader (moved by hand) and follower. Each has its own 24 V supply and its own official USB-to-CAN adapter (candleLight, `gs_usb`, USB ID `1d50:606f`).
- Two separate SocketCAN buses at 1,000,000 bps. Never wire the two arms' CAN lines together.
- Planned persistent names are `can_leader1` and `can_follower1`, pinned to adapter USB serials. Today the Alienware still uses `can0` for the follower (USB `3-2`, serial `002D00434148570D20343133`) and `can1` for the leader (USB `3-7`, serial `002F00324148570B20343133`), and every command in `docs/` uses `can0`/`can1`.

## Firmware status (Dec 24, 2026)

- Leader: main controller `S-V1.8-6`.
- Follower: before the upgrade, main controller `S-V1.8-6` and joint drivers `V2.0.4`. The upgrade to the merged PiPER-H package `MC S-V1.9-1 / DRV V2.0.8` with ArmRobotUA V1.6.3 failed partway and wiped the J1 and J2 drive firmware. AgileX support then found J1 and J3 abnormal and is sending replacement hardware. Do not run the follower until it is repaired.
- The plugin hardcodes `C_PiperInterface_V2`. Firmware `>= 1.8-8` needs `C_PiperInterface_V3`, which needs `piper_sdk >= 0.7.0a1`. Check firmware before teleop when the follower comes back.

## Cameras

- `front`: Logitech C922, overhead, index `2` (`/dev/video2`).
- `fisheye`: Arducam, wrist, index `0` (`/dev/video0`).
- 640x480, capture 30 fps, `fourcc=MJPG`, V4L2 backend; datasets record at 15 fps. Do not put both cameras on one saturated USB 2 hub.

## Layout

- `push-demo/`: finished gripperless tape-push writeup.
- `gripper-pick-place/`: current pick-and-place writeup and `hardware/` (wrist-mount flange STEP).
- `docs/`: shared commands, progress notes, and disconnect behavior.
- `scripts/`: helper scripts. `scripts/can_status_window.py` is read-only.
- `configs/`: small text configs per task. No secrets.

Datasets (`~/.cache/huggingface/lerobot/local/...`), videos, training outputs (`/home/rafael/piper-arms/outputs/`), and checkpoints stay on the Alienware and are gitignored. Never commit `.env`, tokens, or the venv.

## Common commands

Full copy-paste versions are in [docs/commands.md](docs/commands.md).

```bash
# Read-only CAN status (no motion, no transmit)
python3 /home/rafael/piper-lerobot/scripts/can_status_window.py

# Bring up CAN (sudo; Rafael runs it)
sudo ip link set can0 down && sudo ip link set can0 type can bitrate 1000000 && sudo ip link set can0 up && sudo ip link set can0 txqueuelen 1000
sudo ip link set can1 down && sudo ip link set can1 type can bitrate 1000000 && sudo ip link set can1 up
ip -details link show can0

# Pre-record camera and CAN check (no motion)
/home/rafael/piper-arms/.venv/bin/python /home/rafael/piper-arms/pre_record_check.py

# Find cameras
lerobot-find-cameras opencv
```

Record, train, deploy, and stop-on-pass: see `docs/commands.md`. Record and deploy move the arms.

## Git

- Work on a branch and open a PR. Never force-push `main`.
- `main` has commits Rafael made in the GitHub web editor; pull before you push.

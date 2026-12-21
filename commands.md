# Commands

These are the current copy-paste commands for the Alienware. They were checked against that machine on December 20, 2026. Do not run record, train, or deploy unless the arms are clear and someone is watching them. Connect still enables the follower and homes it.

## Current ports and cameras

- Follower CAN: `can0`, USB `3-2`, adapter serial `002D00434148570D20343133`
- Leader CAN: `can1`, USB `3-7`, adapter serial `002F00324148570B20343133`
- Camera index `0`: Arducam, wrist view, `/dev/video0`
- Camera index `2`: C922, overhead view, `/dev/video2`

New recordings use one label rule: `front` is the overhead C922, and `fisheye` is the wrist Arducam. With the cameras in the current USB ports, that is `front` index `2` and `fisheye` index `0`.

The old usable dataset `local/piper_push15_20261220_000630_usable` is left as it is. Most of those episodes stored the views under swapped names. In usable episodes 1 through 36, `front` is the wrist camera and `fisheye` is the overhead camera. Only usable episode 0 stored the overhead view as `front`. Deploy of the model trained on that dataset still uses the swapped order: `front` index `0`, `fisheye` index `2`. Do not resume that old dataset with the new labels.

## Pre-record check

Run this before every new recording. It does not move the arms and it does not start a recording. It confirms by USB serial that `can0` is the follower and `can1` is the leader, and by device name that the overhead C922 and the wrist Arducam are on the indices the new record command uses.

```bash
/home/rafael/piper-arms/.venv/bin/python /home/rafael/piper-arms/pre_record_check.py
```

The check prints `PASS` only when those serials and names match. If it prints `FAIL`, do not record.

To check the two views by eye, save one still from each record camera:

```bash
/home/rafael/piper-arms/.venv/bin/python /home/rafael/piper-arms/pre_record_check.py --stills /tmp/pre-record-stills
```

`front.jpg` should show the table from above. `fisheye.jpg` should show the close wrist view. Then record.

## CAN bring-up

Both adapters run at 1 Mbit/s.

```bash
sudo ip link set can0 down
sudo ip link set can0 type can bitrate 1000000
sudo ip link set can0 up
sudo ip link set can0 txqueuelen 1000

sudo ip link set can1 down
sudo ip link set can1 type can bitrate 1000000
sudo ip link set can1 up
```

## can0 reset

Use this if `can0` leaves `ERROR-ACTIVE`. It does not move the arm by itself.

```bash
sudo ip link set can0 down
sudo ip link set can0 type can bitrate 1000000
sudo ip link set can0 up
sudo ip link set can0 txqueuelen 1000
```

Check the result with `ip -details link show can0`. The state should be `ERROR-ACTIVE`, bitrate `1000000`, and `qlen 1000`.

## Record

Run the pre-record check first. New recordings use `front` for the overhead C922 and `fisheye` for the wrist Arducam. Dataset recording is 15 FPS. The cameras capture at 30 FPS with `fourcc=MJPG` and the V4L2 backend. A new `repo_id` gets a timestamp suffix. Start a new dataset. Do not add these labels onto the old swapped dataset.

```bash
/home/rafael/piper-arms/.venv/bin/lerobot-record \
  --robot.type=piper_follower \
  --robot.port=can0 \
  --robot.cameras="{ front: {type: opencv, index_or_path: 2, width: 640, height: 480, fps: 30, fourcc: MJPG, backend: V4L2}, fisheye: {type: opencv, index_or_path: 0, width: 640, height: 480, fps: 30, fourcc: MJPG, backend: V4L2}}" \
  --teleop.type=piper_leader \
  --teleop.port=can1 \
  --dataset.repo_id=local/piper_push15 \
  --dataset.single_task="Push the object" \
  --dataset.fps=15 \
  --dataset.episode_time_s=60 \
  --dataset.reset_time_s=60 \
  --dataset.num_episodes=10 \
  --dataset.push_to_hub=false
```

## Resume recording

Resume a new dataset only if that dataset was recorded with the same label rule: `front` overhead C922, `fisheye` wrist Arducam. Resume needs the stamped dataset name and its root. On resume, `num_episodes` is the number of new episodes to add.

```bash
/home/rafael/piper-arms/.venv/bin/lerobot-record \
  --resume=true \
  --robot.type=piper_follower \
  --robot.port=can0 \
  --robot.cameras="{ front: {type: opencv, index_or_path: 2, width: 640, height: 480, fps: 30, fourcc: MJPG, backend: V4L2}, fisheye: {type: opencv, index_or_path: 0, width: 640, height: 480, fps: 30, fourcc: MJPG, backend: V4L2}}" \
  --teleop.type=piper_leader \
  --teleop.port=can1 \
  --dataset.repo_id=local/piper_push15_STAMP \
  --dataset.root=/home/rafael/.cache/huggingface/lerobot/local/piper_push15_STAMP \
  --dataset.single_task="Push the object" \
  --dataset.fps=15 \
  --dataset.episode_time_s=60 \
  --dataset.reset_time_s=60 \
  --dataset.num_episodes=10 \
  --dataset.push_to_hub=false
```

Replace `STAMP` with the timestamp of the new dataset. Do not resume `local/piper_push15_20261220_000630`.

Keep the record terminal focused. Right arrow or `n` ends the take. Left arrow or `r` rerecords. Escape or `q` stops the session.

## Train

Train on the 37-episode usable copy, not the original recording folder.

```bash
/home/rafael/piper-arms/.venv/bin/lerobot-train \
  --dataset.repo_id=local/piper_push15_20261220_000630_usable \
  --dataset.root=/home/rafael/.cache/huggingface/lerobot/local/piper_push15_20261220_000630_usable \
  --policy.type=act \
  --policy.device=cuda \
  --policy.push_to_hub=false \
  --trackio.push_to_hub=false \
  --job_name=piper_push15_act \
  --output_dir=/home/rafael/piper-arms/outputs/train/piper_push15_act \
  --steps=100000 \
  --batch_size=8
```

## Deploy

Display stays off unless the optional display flags are added. The camera order matches the swapped training names.

```bash
/home/rafael/piper-arms/.venv/bin/lerobot-rollout \
  --strategy.type=base \
  --policy.path=/home/rafael/piper-arms/outputs/train/piper_push15_act/checkpoints/last/pretrained_model \
  --robot.type=piper_follower \
  --robot.port=can0 \
  --robot.cameras="{ front: {type: opencv, index_or_path: 0, width: 640, height: 480, fps: 30, fourcc: MJPG, backend: V4L2}, fisheye: {type: opencv, index_or_path: 2, width: 640, height: 480, fps: 30, fourcc: MJPG, backend: V4L2}}" \
  --fps=15 \
  --device=cuda \
  --task="Push the object" \
  --duration=40
```

Optional display, using the frames the rollout already receives:

```bash
--display_data=true --display_mode=rerun
```

## Stop on pass

This launcher uses the same deploy settings. It watches the fisheye overhead frame already captured by the rollout. After 3 consecutive pass frames, it ends the policy loop. Existing teardown then returns the arm and disconnects, and disconnect still parks the follower.

```bash
/home/rafael/piper-arms/.venv/bin/python /home/rafael/piper-arms/roll_square_check/rollout_until_square.py
```

Add the display flags after that command if the Rerun view is wanted. The blue squares and the overhead camera have to stay where they were when the check was set up.

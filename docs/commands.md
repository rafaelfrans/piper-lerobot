# Commands

These are the current copy-paste commands for the Alienware. They were checked against that machine on December 21, 2026. Do not run record, train, or deploy unless the arms are clear and someone is watching them. Connect still enables the follower and homes it.

## Current ports and cameras

- Follower CAN: `can0`, USB `3-2`, adapter serial `002D00434148570D20343133`
- Leader CAN: `can1`, USB `3-7`, adapter serial `002F00324148570B20343133`
- Camera index `0`: Arducam, wrist view, `/dev/video0`
- Camera index `2`: C922, overhead view, `/dev/video2`

New recordings and the fine-tuned policy use one label rule: `front` is the overhead C922, and `fisheye` is the wrist Arducam. With the cameras in the current USB ports, that is `front` index `2` and `fisheye` index `0`.

Training uses the relabeled copy `local/piper_push15_20261220_000630_usable_relabeled`. In that copy, `front` is the overhead C922 view and `fisheye` is the wrist Arducam view. The original recording and the old usable dataset are left as they are. Do not resume the old dataset with the new labels.

The current deploy policy is the fine-tune at `piper_push_combined_20261221_finetune`. It expects `front` index `2` and `fisheye` index `0`. The older `piper_push15_act` checkpoint was trained on swapped labels and still needs the old order if used.

## CAN status window

Open this before record or deploy. It is read-only. It does not enable, home, connect a robot, transmit CAN, reset an interface, or move the arms. Lights staying on does not prove a bus is receiving. The window shows whether data frames actually arrived in the last two seconds.

```bash
python3 /home/rafael/piper-lerobot/scripts/can_status_window.py
```

Each row is one bus: `can0` follower and `can1` leader. GOOD means the interface is up, CAN state is ERROR-ACTIVE, bitrate is 1000000, and frames are arriving. If a bus is silent, follow the line in the window. Power is shown as on only when that arm's status frames are arriving. Otherwise power is unknown.

## Pre-record check

Run this before every new recording. It does not move the arms and it does not start a recording. It confirms by USB serial that `can0` is the follower and `can1` is the leader, and by device name that the overhead C922 and the wrist Arducam are on the indices the new record command uses.

```bash
/home/rafael/piper-arms/.venv/bin/python /home/rafael/piper-arms/pre_record_check.py
```

The check prints `PASS` only when those serials and names match. If it prints `FAIL`, do not record.

To check the two views by eye, save one still from each record camera:

```bash
/home/rafael/piper-arms/pre_record_check.py --stills /tmp/pre-record-stills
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

Run the pre-record check first. New recordings use `local/piper_push_correct`, with `front` index `2` for the overhead C922 and `fisheye` index `0` for the wrist Arducam. Dataset recording is 15 FPS. The cameras capture at 30 FPS with `fourcc=MJPG` and the V4L2 backend. A new `repo_id` gets a timestamp suffix. Do not add these labels onto the old swapped dataset.

```bash
lerobot-record \
  --robot.type=piper_follower \
  --robot.port=can0 \
  --robot.cameras="{ front: {type: opencv, index_or_path: 2, width: 640, height: 480, fps: 30, fourcc: MJPG, backend: V4L2}, fisheye: {type: opencv, index_or_path: 0, width: 640, height: 480, fps: 30, fourcc: MJPG, backend: V4L2}}" \
  --teleop.type=piper_leader \
  --teleop.port=can1 \
  --dataset.repo_id=local/piper_push_correct \
  --dataset.single_task="Push the object" \
  --dataset.fps=15 \
  --dataset.episode_time_s=60 \
  --dataset.reset_time_s=60 \
  --dataset.num_episodes=10 \
  --dataset.push_to_hub=false
```

## Resume recording

Resume `local/piper_push_correct` only after that dataset has been recorded with `front` index `2` and `fisheye` index `0`. Resume needs the stamped dataset name and its root. On resume, `num_episodes` is the number of new episodes to add.

```bash
lerobot-record \
  --resume=true \
  --robot.type=piper_follower \
  --robot.port=can0 \
  --robot.cameras="{ front: {type: opencv, index_or_path: 2, width: 640, height: 480, fps: 30, fourcc: MJPG, backend: V4L2}, fisheye: {type: opencv, index_or_path: 0, width: 640, height: 480, fps: 30, fourcc: MJPG, backend: V4L2}}" \
  --teleop.type=piper_leader \
  --teleop.port=can1 \
  --dataset.repo_id=local/piper_push_correct_STAMP \
  --dataset.root=/home/rafael/.cache/huggingface/lerobot/local/piper_push_correct_STAMP \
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

Train on the 37-episode relabeled copy, where `front` is the overhead view and `fisheye` is the wrist view. Write the new run to its own output folder so the current policy checkpoint stays in place.

```bash
lerobot-train \
  --dataset.repo_id=local/piper_push15_20261220_000630_usable_relabeled \
  --dataset.root=/home/rafael/.cache/huggingface/lerobot/local/piper_push15_20261220_000630_usable_relabeled \
  --policy.type=act \
  --policy.device=cuda \
  --policy.push_to_hub=false \
  --trackio.push_to_hub=false \
  --job_name=piper_push15_act_relabeled \
  --output_dir=/home/rafael/piper-arms/outputs/train/piper_push15_act_relabeled \
  --steps=100000 \
  --batch_size=8
```

## Deploy

Display stays off unless the optional display flags are added. Use the fine-tuned combined policy with `front` index `2` (overhead C922) and `fisheye` index `0` (wrist Arducam).

```bash
lerobot-rollout \
  --strategy.type=base \
  --policy.path=/home/rafael/piper-arms/outputs/train/piper_push_combined_20261221_finetune/checkpoints/last/pretrained_model \
  --robot.type=piper_follower \
  --robot.port=can0 \
  --robot.cameras="{ front: {type: opencv, index_or_path: 2, width: 640, height: 480, fps: 30, fourcc: MJPG, backend: V4L2}, fisheye: {type: opencv, index_or_path: 0, width: 640, height: 480, fps: 30, fourcc: MJPG, backend: V4L2}}" \
  --fps=15 \
  --device=cuda \
  --task="Push the object" \
  --duration=40
```

Optional display, using the frames the rollout already receives:

```bash
--display_data=true --display_mode=rerun
```

A success stop, Ctrl+C, or a clean duration end all run the same teardown: return to the start pose, then disconnect. Disconnect now skips parking and only disables torque. Connect home is unchanged (`INITIALIZE_POSITION`, speed 30). After disconnect the follower is limp; support the arm. Rollout still returns to the start pose before that disable unless `--return_to_initial_position=false`. See [disconnect](soft-disconnect-park.md).

## Stop on pass

This launcher uses the fine-tuned deploy settings above. It watches the `front` overhead frame already captured by the rollout. After 3 consecutive pass frames, it ends the policy loop. Existing teardown then returns the arm and disconnects. Disconnect disables torque and skips parking.

```bash
/home/rafael/piper-arms/.venv/bin/python /home/rafael/piper-arms/roll_square_check/rollout_until_square.py
```

Add the display flags after that command if the Rerun view is wanted. The blue squares and the overhead camera have to stay where they were when the check was set up.

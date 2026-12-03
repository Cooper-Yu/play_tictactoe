# Play TicTacToe

A ROS 2 application that lets a Piper robotic arm draw on a writing tablet and
play X/O board games through a browser interface. It combines robot motion,
camera-based mark detection, board calibration and game coordination.

[Try it locally](#local-simulation)
· [Run on The Construct](#run-on-the-construct)
· [Explore the code](#repository-structure)

## What it does

| Interface | Main functions |
| --- | --- |
| **Calibration** | View the camera, select the board region, record poses and configure the drawing area. |
| **Canvas** | Draw freehand strokes or load illustrations for the robot to trace. |
| **Arena** | Play X/O games using board rules, move selection and camera-based mark recognition. |

The motion layer plans and checks trajectories, verifies execution feedback and
handles stops. Camera detections are mapped to cells within the selected board
region; detecting an X/O mark and calibrating robot coordinates are separate steps.

**Built with:** Python, ROS 2 Humble, MoveIt 2, OpenCV, a fine-tuned YOLO26n
detector, and HTML/CSS/JavaScript. Gazebo supports simulation workflows.

## Local simulation

To make the project accessible to users without access to The Construct's
physical Piper robot, we built an independent Gazebo simulation and a companion
browser application for local deployment.

The simulation recreates the main interaction workflow of the real-robot project:
calibrate the drawing area, draw with the robotic arm, recognize X/O marks and
play board games through the Calibration, Canvas and Arena interfaces. This lets
users explore a similar hands-on experience on their own computer.

Both services are packaged as Docker images and started together with Docker
Compose, simplifying setup and making it easier to get started.

**[Run the local simulation →](https://github.com/Cooper-Yu/piper-tictactoe-sim#quick-start)**

## Choose how to run

| Goal | Start here |
| --- | --- |
| Run the standalone simulation locally | [Docker simulation repository](https://github.com/Cooper-Yu/piper-tictactoe-sim) — simulation and application images, Compose setup and source. |
| Use the physical Piper through The Construct | [Cloud setup below](#run-on-the-construct) — uses this repository and the rosject's robot environment. |
| Develop against the existing course simulation | [GUI launch guide](tictactoe_gui/README.md) and [motion package](tictactoe_motion/README.md). |

The Docker simulation edition is maintained separately. Its setup supports
Windows PowerShell and Ubuntu WSL and uses its own scene, configuration and licenses.

## Run on The Construct

### Requirements

Use the existing ROS 2 Humble rosject with the physical Piper bridge, camera and
real MoveGroup already running in the same ROS domain. The following commands
reuse the cloud's installed PyTorch, OpenCV and ROS packages; they do not provision
a complete robot environment from an empty machine.

Before replacing an existing checkout, back up its `data/` directory. Recorded
poses, screenshots and game records are excluded from Git and are not restored
by cloning. Check the board corners and drawing height for the current physical setup.

### 1. Get the source

For a new checkout in the standard rosject workspace:

```bash
cd ~/ros2_ws/src
git clone https://github.com/Cooper-Yu/play_tictactoe.git
cd play_tictactoe
```

### 2. Install the project-local Python dependencies

```bash
python3 -m pip install --target .cloud-python --no-deps \
  -r tictactoe_gui/config/cloud-requirements.txt
```

This installs NumPy **1.26.4** and Ultralytics **8.4.138** in `.cloud-python/`.
The real-game launch file adds that directory to its child processes' Python
path, preserving the cloud's system environment. Repeat this step after a fresh clone.

The default X/O model is included at `tictactoe_perception/models/xo_newest.pt`
and is installed with the perception package.

### 3. Build the application

```bash
cd ~/ros2_ws
source /opt/ros/humble/setup.bash
colcon build --base-paths src/play_tictactoe --packages-up-to tictactoe_gui
source install/setup.bash
```

### 4. Start the web application

```bash
ros2 launch tictactoe_gui robot_games_real.launch.py \
  public_url:="$(webpage_address)"
```

Open the URL returned by `webpage_address`:

| Page | URL path |
| --- | --- |
| Calibration | `/` |
| Canvas | `/canvas` |
| Arena | `/game/` |

Startup does not enable or move the arm. Confirm live feedback, pose records and
board calibration before issuing movement. The launch uses gateway port `7000`
and loopback service ports `8765` and `8775`; run one instance at a time.

For output paths, camera-grid configuration and launch arguments, see the
[cloud deployment guide](tictactoe_gui/README.md#cloud-only-real-robot-guis).
The clean-reclone cloud workflow has not been revalidated as part of this README update.

## Repository structure

| Package | Responsibility |
| --- | --- |
| `tictactoe_game/` | Board state, game rules, scoring and move selection. |
| `tictactoe_coordinator/` | Turn coordination and drawing dispatch. |
| `tictactoe_motion/` | Planning, trajectory checks, pose records and drawing primitives. |
| `tictactoe_driver/` | Assemble motion components for simulation or the real robot. |
| `tictactoe_perception/` | Image processing, X/O models and stable move observation. |
| `tictactoe_gui/` | Browser pages, web backends and launch entry points. |
| `tools/` | Simulation session management and dataset/development utilities. |

## Documentation

- [GUI and deployment guide](tictactoe_gui/README.md)
- [Motion interfaces and configuration](tictactoe_motion/README.md)
- [Perception package](tictactoe_perception/README.md) and [model assets](tictactoe_perception/models/README.md)
- [Interrupted-game recovery](tictactoe_gui/docs/game_recovery.md)
- [Drawing materials](tictactoe_motion/tictactoe_motion/canvas/illustrations/README.md)
- [Historical development notes](docs/DEVELOPMENT_NOTES.md)

## Related releases

| Resource | Link |
| --- | --- |
| Standalone simulation source and setup | [Cooper-Yu/piper-tictactoe-sim](https://github.com/Cooper-Yu/piper-tictactoe-sim) |
| Simulation image | [cooper992/piper-tictactoe-simulation](https://hub.docker.com/r/cooper992/piper-tictactoe-simulation) |
| Application image | [cooper992/piper-tictactoe-application](https://hub.docker.com/r/cooper992/piper-tictactoe-application) |
| X/O detector | [Cooper1112/yolo26n-xo-detection](https://huggingface.co/Cooper1112/yolo26n-xo-detection) |
| X/O dataset | [Cooper1112/xo-detection](https://huggingface.co/datasets/Cooper1112/xo-detection) |

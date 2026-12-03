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

## Real robot demonstrations

Recorded on the physical Piper through The Construct. Videos shown at 8× playback.

### Tic-tac-toe and winning line

The robot plays a game and draws the winning line on the tablet.

https://github.com/user-attachments/assets/4fd1d841-5ea6-4b22-a5df-d2e48083a34e

### Freehand — Love You

Freehand strokes drawn in Canvas and traced by the physical robot.

https://github.com/user-attachments/assets/78ed6b0f-e5d6-463b-bea4-371def1664fb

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

Simulation videos shown at 8× playback.

### Tic-tac-toe with live detection

The simulated robot draws the grid and plays a game, with live X/O detections in the camera view.

https://github.com/user-attachments/assets/2c56c195-379e-4510-b2d8-7e52bc9b3645

### Freehand drawing

A heart drawn in Canvas and traced on the simulated tablet.

https://github.com/user-attachments/assets/84678f48-59c4-4111-a341-774c038ea0d1

## Run on The Construct

The following steps require a [The Construct account](https://app.theconstruct.ai/)
and an active subscription or course license that includes access to the **Piper
real-robot lab**. Confirm lab access with The Construct before subscribing;
available labs depend on your account's permissions.

We also provide a **locally deployable simulation and its source code**, so you can
try the project without a The Construct subscription:
[Run the local simulation](https://github.com/Cooper-Yu/piper-tictactoe-sim#quick-start).

### 1. Open the platform and connect the real robot

1. Sign in to [The Construct](https://app.theconstruct.ai/).
2. Open **Real Robot Lab**, select the Piper lab available to your account, and
   book a session if required. This workflow requires access to the physical Piper lab.
3. Run the ROS 2 Humble rosject configured for that Piper lab.
4. Inside the rosject, open the robot connection panel from the bottom toolbar,
   select the Piper and click **Connect** during your session.
5. Confirm that the lab camera view is available and the robot connection is active.

See The Construct's [robot connection guide](https://www.theconstruct.ai/how-to-connect-your-robot-to-the-construct/)
for the connection panel. Use the lab's existing robot registration and environment.

The application expects `/joint_states` and `/camera/D435/color/image_raw`.
A visible lab video alone does not confirm that these ROS topics are available;
the input check in step 5 verifies recent joint and camera messages.

The commands below require the Piper ROS 2 Humble robot environment, including
the robot bridge, camera driver and official MoveIt configuration. They reuse the cloud's installed PyTorch, OpenCV and ROS packages; they do not provision
a complete robot environment from an empty machine.

Before replacing an existing checkout, back up its `data/` directory. Recorded
poses, screenshots and game records are excluded from Git and are not restored
by cloning. Check the board corners and drawing height for the current physical setup.

### 2. Get the source

For a new checkout in the standard rosject workspace:

```bash
cd ~/ros2_ws/src
git clone https://github.com/Cooper-Yu/play_tictactoe.git
cd play_tictactoe
```

### 3. Install dependencies and build

```bash
bash scripts/start_robot_studio.sh --setup
```

This installs NumPy **1.26.4** and Ultralytics **8.4.138** in the project-local
`.cloud-python/` directory, then builds the application in `~/ros2_ws`. System
Python packages are unchanged. Run setup after a fresh clone and after changing
requirements or source code. It reuses the rosject's PyTorch, OpenCV and ROS packages.

The default X/O model is included at `tictactoe_perception/models/xo_newest.pt`
and is installed with the perception package.

### 4. Start MoveGroup

Start the official MoveGroup in a **separate terminal**, with the platform's
robot environment loaded:

```bash
ros2 launch piper_with_gripper_moveit move_group.launch.py
```

If MoveGroup is already running, reuse it. If the package cannot be found, check
the platform's workspace/environment before installing or replacing robot packages.
The application script does not start robot drivers, enable the arm or start MoveGroup.

### 5. Check inputs and start the web application

From the repository root:

```bash
bash scripts/start_robot_studio.sh "$(webpage_address)"
```

The launcher clears stale overlay paths, loads Humble and the standard workspace,
uses Cyclone DDS, and checks Python dependencies, occupied application ports,
one MoveGroup node and recent joint/camera messages before starting the GUIs.
It preserves `ROS_DOMAIN_ID` and `CYCLONEDDS_URI`; use settings matching the platform bridge.
Missing inputs produce a diagnostic instead of automatic driver installation.

For checks only:

```bash
bash scripts/start_robot_studio.sh --check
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
The scripts have local checks; clean-reclone deployment on the current cloud
robot environment still needs validation.

## Repository structure

| Package | Responsibility |
| --- | --- |
| `tictactoe_game/` | Board state, game rules, scoring and move selection. |
| `tictactoe_coordinator/` | Turn coordination and drawing dispatch. |
| `tictactoe_motion/` | Planning, trajectory checks, pose records and drawing primitives. |
| `tictactoe_driver/` | Assemble motion components for simulation or the real robot. |
| `tictactoe_perception/` | Image processing, X/O models and stable move observation. |
| `tictactoe_gui/` | Browser pages, web backends and launch entry points. |
| `scripts/` | Cloud dependency setup, startup input checks and application launch. |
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

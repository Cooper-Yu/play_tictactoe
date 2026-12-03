#!/usr/bin/env bash
# Prepare and launch the application; never start robot drivers or MoveGroup.
set -eo pipefail

if [[ "${1:-}" == --help || $# == 0 ]]; then
  echo 'Usage:'
  echo '  bash scripts/start_robot_studio.sh --setup'
  echo '  bash scripts/start_robot_studio.sh --check'
  echo '  bash scripts/start_robot_studio.sh "$(webpage_address)"'
  exit 0
fi

if [[ "${1:-}" != --clean-environment ]]; then
  exec env -i HOME="$HOME" USER="${USER:-user}" LANG=C.UTF-8 \
    PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin \
    ROS_DOMAIN_ID="${ROS_DOMAIN_ID:-0}" RMW_IMPLEMENTATION=rmw_cyclonedds_cpp \
    CYCLONEDDS_URI="${CYCLONEDDS_URI:-}" \
    bash --noprofile --norc "$0" --clean-environment "$@"
fi
shift

repo="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
workspace="$HOME/ros2_ws"
if [[ "$repo" != "$workspace/src/play_tictactoe" ]]; then
  echo 'Use the standard checkout: ~/ros2_ws/src/play_tictactoe' >&2
  exit 2
fi
if [[ ! -r /opt/ros/humble/setup.bash ]]; then
  echo 'ROS 2 Humble is missing. Use the configured The Construct rosject.' >&2
  exit 2
fi
source /opt/ros/humble/setup.bash

if [[ $# != 1 ]]; then
  echo 'Supply exactly --setup, --check, or the public webpage URL.' >&2
  exit 2
fi
cd "$repo"
if [[ "$1" == --setup ]]; then
  python3 -m pip install --upgrade --target "$repo/.cloud-python" --no-deps \
    -r "$repo/tictactoe_gui/config/cloud-requirements.txt"
  cd "$workspace"
  colcon build --base-paths "$repo" --packages-up-to tictactoe_gui
  echo 'Setup complete. Connect the robot/camera and start MoveGroup separately.'
  echo 'Then: bash ~/ros2_ws/src/play_tictactoe/scripts/start_robot_studio.sh "$(webpage_address)"'
  exit 0
fi

if [[ ! -r "$workspace/install/setup.bash" ]]; then
  echo 'Workspace not built. Run this script with --setup first.' >&2
  exit 2
fi
source "$workspace/install/setup.bash"
set -u
export PYTHONPATH="$repo/.cloud-python:${PYTHONPATH:-}"
if [[ "$1" == --check ]]; then
  exec timeout 40s python3 "$repo/scripts/check_cloud_runtime.py"
fi
python3 - "$1" <<'PY'
import sys
from urllib.parse import urlparse
url = urlparse(sys.argv[1])
if url.scheme not in ('http', 'https') or not url.netloc:
    raise SystemExit('Supply the URL returned by webpage_address.')
PY
timeout 40s python3 "$repo/scripts/check_cloud_runtime.py"
exec ros2 launch tictactoe_gui robot_games_real.launch.py public_url:="$1"

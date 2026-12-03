"""Read-only cloud startup checks; no service calls or trajectory goals."""
import importlib
import math
import socket
import sys
import time
from pathlib import Path

CAMERA_TOPIC = '/camera/D435/color/image_raw'


def graph_errors(names, joint_age, camera_age):
    """Describe missing application inputs, using monotonic receipt ages."""
    errors = []
    if names.count('move_group') != 1:
        errors.append('Expected one move_group node. Start the official MoveGroup in '
                      'another terminal; do not start a duplicate.')
    if any('gazebo' in name for name in names):
        errors.append('Gazebo found in the real-robot ROS domain. Check ROS_DOMAIN_ID.')
    if joint_age is None or joint_age > 1.0:
        errors.append('No fresh /joint_states. Connect the physical robot bridge '
                      'and check its controller/ROS domain.')
    if camera_age is None or camera_age > 3.0:
        errors.append(f'No recent images on {CAMERA_TOPIC}. Connect the platform camera '
                      'or start its driver. A ROS topic is not an installable package.')
    return errors


def check_dependencies():
    """Check the isolated Python packages and installed application assets."""
    repo = Path(__file__).resolve().parents[1]
    for name, version in [('numpy', '1.26.4'), ('ultralytics', '8.4.138')]:
        module = importlib.import_module(name)
        if module.__version__ != version or not Path(module.__file__).resolve().is_relative_to(
                repo / '.cloud-python'):
            raise RuntimeError(f'{module.__name__} must use the project-local version {version}; '
                               'run start_robot_studio.sh --setup.')
    for name in ('cv2', 'torch', 'cv_bridge'):
        importlib.import_module(name)
    from ament_index_python.packages import get_package_share_directory
    gui = Path(get_package_share_directory('tictactoe_gui')).resolve()
    workspace = Path.home() / 'ros2_ws'
    if not gui.is_relative_to((workspace / 'install').resolve()):
        raise RuntimeError('The application resolves to an unexpected workspace. Run --setup.')
    perception = Path(get_package_share_directory('tictactoe_perception'))
    for path in [gui / 'launch/robot_games_real.launch.py',
                 perception / 'models/xo_newest.pt']:
        if not path.is_file():
            raise RuntimeError(f'Missing installed asset: {path}. Run --setup.')


def observe_graph(duration=10.0):
    """Subscribe briefly to feedback; do not publish or invoke robot services."""
    import rclpy
    from rclpy.qos import qos_profile_sensor_data
    from sensor_msgs.msg import Image, JointState
    rclpy.init(args=[])
    node = rclpy.create_node('robot_studio_startup_check')
    received = {'joint': None, 'camera': None}

    def joints(message):
        values = dict(zip(message.name, message.position))
        if len(message.name) == len(message.position) and all(
                math.isfinite(values.get(f'joint{i}', float('nan'))) for i in range(1, 7)):
            received['joint'] = time.monotonic()

    def image(message):
        if message.width > 0 and message.height > 0 and len(message.data) > 0:
            received['camera'] = time.monotonic()

    try:
        node.create_subscription(JointState, '/joint_states', joints, qos_profile_sensor_data)
        node.create_subscription(Image, CAMERA_TOPIC, image, qos_profile_sensor_data)
        end = time.monotonic() + duration
        errors = ['ROS discovery has not completed.']
        while time.monotonic() < end:
            rclpy.spin_once(node, timeout_sec=0.1)
            now = time.monotonic()
            names = [name for name, _ in node.get_node_names_and_namespaces()]
            ages = {key: None if value is None else now - value
                    for key, value in received.items()}
            errors = graph_errors(names, ages['joint'], ages['camera'])
            if not errors:
                return
        raise RuntimeError('\n'.join(errors))
    finally:
        node.destroy_node()
        rclpy.shutdown()


def main():
    try:
        for port in (7000, 8765, 8775):
            with socket.socket() as probe:
                probe.settimeout(0.25)
                if probe.connect_ex(('127.0.0.1', port)) == 0:
                    raise RuntimeError(f'Port {port} is in use. Check the existing application.')
        check_dependencies()
        observe_graph()
    except Exception as error:
        print(f'Startup check failed: {error}', file=sys.stderr)
        return 2
    print('Startup inputs available: MoveGroup, recent joint feedback and camera images.\n'
          'The application still checks controllers, TF, execution and calibration.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

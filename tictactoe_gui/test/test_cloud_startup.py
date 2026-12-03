"""Cloud deployment checks without connecting to or controlling a robot."""
import importlib.util
import os
import shutil
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

SCRIPT = Path(__file__).resolve().parents[2] / 'scripts/check_cloud_runtime.py'
SPEC = importlib.util.spec_from_file_location('cloud_startup', SCRIPT)
startup = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(startup)


@pytest.mark.parametrize('names,joints,camera,expected', [
    ([], 0.1, 0.1, 'MoveGroup'),
    (['move_group', 'move_group'], 0.1, 0.1, 'MoveGroup'),
    (['move_group'], None, 0.1, '/joint_states'),
    (['move_group'], 1.1, 0.1, '/joint_states'),
    (['move_group'], 0.1, None, 'not an installable package'),
    (['move_group'], 0.1, 3.1, 'recent images'),
    (['move_group', 'gazebo'], 0.1, 0.1, 'ROS_DOMAIN_ID'),
])
def test_missing_or_conflicting_runtime_is_rejected(names, joints, camera, expected):
    assert expected in '\n'.join(startup.graph_errors(names, joints, camera))


def test_one_movegroup_and_recent_inputs_pass_the_input_check():
    assert startup.graph_errors(['move_group'], 0.1, 0.1) == []


def test_wrong_numpy_is_rejected_before_importing_vision_stack(monkeypatch):
    calls = []

    def load(name):
        calls.append(name)
        return SimpleNamespace(__name__=name, __version__='2.0.0', __file__='/tmp/numpy.py')

    monkeypatch.setattr(startup.importlib, 'import_module', load)
    with pytest.raises(RuntimeError, match='project-local version 1.26.4'):
        startup.check_dependencies()
    assert calls == ['numpy']


def test_dependency_failure_prevents_ros_discovery(monkeypatch, capsys):
    class FreePort:
        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def settimeout(self, timeout):
            pass

        def connect_ex(self, address):
            return 1

    monkeypatch.setattr(startup.socket, 'socket', FreePort)

    def fail():
        raise RuntimeError('Missing cloud dependency')

    monkeypatch.setattr(startup, 'check_dependencies', fail)
    monkeypatch.setattr(startup, 'observe_graph', lambda: pytest.fail('must not observe ROS'))
    assert startup.main() == 2
    assert 'Missing cloud dependency' in capsys.readouterr().err


def shell_fixture(tmp_path):
    repo = tmp_path / 'ros2_ws/src/play_tictactoe'
    (repo / 'scripts').mkdir(parents=True)
    shutil.copy2(SCRIPT.with_name('start_robot_studio.sh'), repo / 'scripts')
    (repo / 'tictactoe_gui/config').mkdir(parents=True)
    (repo / 'tictactoe_gui/config/cloud-requirements.txt').write_text('numpy==1.26.4\n')
    (tmp_path / 'ros2_ws/install').mkdir()
    (tmp_path / 'ros2_ws/install/setup.bash').write_text(':\n')
    bin_dir = tmp_path / 'fake-bin'
    bin_dir.mkdir()
    log = tmp_path / 'commands.log'
    env = {**os.environ, 'HOME': str(tmp_path), 'PATH': str(bin_dir) + ':' + os.environ['PATH'],
           'COMMAND_LOG': str(log)}
    for name in ('python3', 'colcon', 'ros2'):
        command = bin_dir / name
        command.write_text('#!/bin/bash\nprintf "%s\\n" "' + name + ' $*" >> "$COMMAND_LOG"\n'
                           'if [[ "$*" == *check_cloud_runtime.py* ]]; then exit 12; fi\n')
        command.chmod(0o755)
    return repo, log, env


@pytest.mark.skipif(not Path('/opt/ros/humble/setup.bash').is_file(), reason='Humble fixture')
def test_setup_routes_only_to_local_pip_and_application_build(tmp_path):
    repo, log, env = shell_fixture(tmp_path)
    result = subprocess.run(['bash', str(repo / 'scripts/start_robot_studio.sh'),
                             '--clean-environment', '--setup'], env=env, capture_output=True)
    assert result.returncode == 0, result.stderr
    calls = log.read_text()
    assert 'pip install --upgrade --target ' + str(repo / '.cloud-python') in calls
    assert '--no-deps' in calls
    assert '--packages-up-to tictactoe_gui' in calls
    assert 'ros2 ' not in calls


@pytest.mark.skipif(not Path('/opt/ros/humble/setup.bash').is_file(), reason='Humble fixture')
def test_failed_preflight_prevents_application_launch(tmp_path):
    repo, log, env = shell_fixture(tmp_path)
    result = subprocess.run(['bash', str(repo / 'scripts/start_robot_studio.sh'),
                             '--clean-environment', 'https://example.com/webpage/'],
                            env=env, capture_output=True)
    assert result.returncode == 12
    assert 'check_cloud_runtime.py' in log.read_text()
    assert 'ros2 ' not in log.read_text()

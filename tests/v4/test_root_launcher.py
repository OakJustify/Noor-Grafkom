import json
import subprocess
import sys
from pathlib import Path
from shutil import copyfile


ROOT = Path(__file__).resolve().parents[2]


def test_launcher_defaults_to_the_title_menu_without_a_local_venv(tmp_path):
    launcher = tmp_path / 'main.py'
    copyfile(ROOT / 'main.py', launcher)
    entry = tmp_path / 'src' / 'play_nur.py'
    entry.parent.mkdir()
    entry.write_text('import json, sys\nprint(json.dumps(sys.argv[1:]))\n', encoding='utf-8')
    run = subprocess.run([sys.executable, str(launcher)], cwd=tmp_path, capture_output=True, text=True, timeout=15)
    assert run.returncode == 0, run.stderr
    assert json.loads(run.stdout) == ['--menu']


def test_launcher_forwards_flags_to_the_game_from_another_directory(tmp_path):
    run = subprocess.run(
        [sys.executable, str(ROOT / 'main.py'), '--room', '3', '--headless', '--frames', '2',
         '--no-save', '--report', 'launch.json'],
        cwd=tmp_path, capture_output=True, text=True, timeout=45,
    )
    assert run.returncode == 0, run.stderr
    game = json.loads((tmp_path / 'launch.json').read_bytes())['simulation']
    assert game['state'] == 'playing' and game['region'] == 3

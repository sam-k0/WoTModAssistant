import os
import sys
from pathlib import Path

# Make the ModManagerGUI source packages (modcore, etc.) importable in tests.
SRC_DIR = Path(__file__).resolve().parent.parent / "ModManagerGUI" / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import zipfile

import pytest

from modcore.config import Config, ConfigIO


@pytest.fixture
def qapp():
    """A single shared offscreen QApplication for GUI-widget tests."""
    from PySide6 import QtWidgets

    app = QtWidgets.QApplication.instance()
    if app is None:
        app = QtWidgets.QApplication([])
    yield app


@pytest.fixture
def env(tmp_path, monkeypatch):
    """Isolate the XDG config and cache directories to a temp dir."""
    config_home = tmp_path / "config"
    cache_home = tmp_path / "cache"
    monkeypatch.setenv("XDG_CONFIG_HOME", str(config_home))
    monkeypatch.setenv("XDG_CACHE_HOME", str(cache_home))
    return tmp_path


@pytest.fixture
def game_dir(env):
    """Create a fake game install dir with a mods/version folder and a config."""
    game = env / "game"
    (game / "mods" / "1.0.0").mkdir(parents=True)
    ConfigIO.write_config(Config(GameInstallDir=str(game)))
    return game


@pytest.fixture
def manager(game_dir):
    """A ModManager backed by the temp game dir from the game_dir fixture."""
    from modcore.manager import ModManager

    return ModManager(json_output=True)


@pytest.fixture
def make_wotmod():
    """Factory that writes a .wotmod zip containing a meta.xml."""

    def _make(path, mod_id, name="Test Mod", version="1.0.0",
              description="A test mod", wgid="12345"):
        meta = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            "<mod>\n"
            f"  <name>{name}</name>\n"
            f"  <version>{version}</version>\n"
            f"  <id>{mod_id}</id>\n"
            f"  <description>{description}</description>\n"
            f"  <wgid>{wgid}</wgid>\n"
            "</mod>\n"
        )
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("meta.xml", meta)
        return path

    return _make

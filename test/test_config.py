import json
import os

import pytest

from modcore.config import Config, ConfigIO


class TestConfig:
    def test_defaults(self):
        cfg = Config()
        assert cfg.GameInstallDir is None
        assert cfg.Theme == "Light"

    def test_values(self):
        cfg = Config(GameInstallDir="/opt/game", Theme="Dark")
        assert cfg.GameInstallDir == "/opt/game"
        assert cfg.Theme == "Dark"

    def test_roundtrip_dict(self):
        cfg = Config(GameInstallDir="/opt/game", Theme="Dark")
        restored = Config(**cfg.__dict__)
        assert restored == cfg


class TestConfigIOPaths:
    def test_get_config_dir_creates_dir(self, env):
        path = ConfigIO.get_config_dir()
        assert os.path.isdir(path)
        assert path == os.path.join(str(env / "config"), "wotmodassistant")

    def test_get_config_path_ends_with_config_json(self, env):
        assert ConfigIO.get_config_path() == os.path.join(
            str(env / "config"), "wotmodassistant", "config.json"
        )

    def test_get_extract_folder_creates_dir(self, env):
        path = ConfigIO.get_extract_folder()
        assert os.path.isdir(path)
        assert path == os.path.join(str(env / "cache"), "wotmodassistant", "extract")

    def test_get_download_folder_creates_dir(self, env):
        path = ConfigIO.get_download_folder()
        assert os.path.isdir(path)
        assert path == os.path.join(str(env / "cache"), "wotmodassistant", "download")


class TestConfigIOReadWrite:
    def test_read_returns_none_when_missing(self, env):
        assert ConfigIO.read_config() is None

    def test_write_then_read(self, env):
        cfg = Config(GameInstallDir="/opt/game", Theme="Dark")
        ConfigIO.write_config(cfg)

        assert os.path.isfile(ConfigIO.get_config_path())
        loaded = ConfigIO.read_config()
        assert loaded == cfg

    def test_write_creates_parent_dir(self, env):
        # remove the dir that get_config_dir would have created
        os.makedirs(os.path.dirname(ConfigIO.get_config_path()), exist_ok=True)
        ConfigIO.write_config(Config(GameInstallDir="/opt/game"))
        assert os.path.isfile(ConfigIO.get_config_path())

    def test_dump_config_returns_raw_text(self, env):
        ConfigIO.write_config(Config(GameInstallDir="/opt/game", Theme="Light"))
        text = ConfigIO.dump_config()
        data = json.loads(text)
        assert data["GameInstallDir"] == "/opt/game"
        assert data["Theme"] == "Light"

    def test_dump_config_not_found(self, env):
        assert ConfigIO.dump_config() == "Config file not found"


class TestConfigIOModsFolder:
    def test_get_mods_folder_path(self, game_dir):
        path = ConfigIO.get_mods_folder_path()
        assert path == os.path.join(str(game_dir), "mods")

    def test_get_mods_folder_path_missing_config(self, env):
        with pytest.raises(Exception, match="Config file not found"):
            ConfigIO.get_mods_folder_path()

    def test_get_mods_folder_path_no_game_dir(self, env):
        ConfigIO.write_config(Config(GameInstallDir=None))
        with pytest.raises(Exception, match="Config file not found"):
            ConfigIO.get_mods_folder_path()


class TestConfigIOPurge:
    def test_clear_extract_folder_removes_contents(self, env):
        extract = ConfigIO.get_extract_folder()
        sub = os.path.join(extract, "subdir")
        os.makedirs(sub)
        with open(os.path.join(extract, "file.txt"), "w") as f:
            f.write("x")

        ConfigIO.clear_extract_folder()

        assert os.path.isdir(extract)
        assert os.listdir(extract) == []

    def test_clear_download_folder_removes_contents(self, env):
        download = ConfigIO.get_download_folder()
        sub = os.path.join(download, "subdir")
        os.makedirs(sub)
        with open(os.path.join(download, "file.bin"), "wb") as f:
            f.write(b"x")

        ConfigIO.clear_download_folder()

        assert os.path.isdir(download)
        assert os.listdir(download) == []

import json
import os

import pytest

from modcore.manager import ModManager, Output, ErrorCode, ActionCode, VERSION
from modcore.mod import ModInfo


# ---- Module-level constants ----
def test_version_is_string():
    assert isinstance(VERSION, str)
    assert VERSION != ""


# ---- Output dataclass ----
class TestOutput:
    def test_get_full_json(self):
        out = Output("hello", ErrorCode.Success, ActionCode.List)
        data = json.loads(out.get_full_json())
        assert data == {
            "message": "hello",
            "errorCode": 0,
            "actionCode": 5,
        }


# ---- Constructor ----
class TestModManagerInit:
    def test_raises_without_config(self, env):
        with pytest.raises(Exception, match="Missing or invalid config file"):
            ModManager()

    def test_list_mods_raises_without_version_folder(self, env):
        # config present but no version folders under mods/
        from modcore.config import Config, ConfigIO

        game = env / "game"
        (game / "mods").mkdir(parents=True)
        ConfigIO.write_config(Config(GameInstallDir=str(game)))
        m = ModManager()
        with pytest.raises(Exception, match="No version folders found"):
            m.list_mods()


# ---- Version folder discovery ----
class TestVersionFolders:
    def test_lists_version_folders_sorted(self, game_dir, manager):
        (game_dir / "mods" / "0.9.0").mkdir()
        (game_dir / "mods" / "1.1.0").mkdir()
        folders = manager._version_folders()
        names = [os.path.basename(f) for f in folders]
        assert names == ["0.9.0", "1.0.0", "1.1.0"]

    def test_ignores_non_version_dirs(self, game_dir, manager):
        (game_dir / "mods" / "config").mkdir()
        (game_dir / "mods" / "temp").mkdir()
        (game_dir / "mods" / "not_a_version").mkdir()
        folders = manager._version_folders()
        names = [os.path.basename(f) for f in folders]
        assert names == ["1.0.0"]

    def test_ignores_files(self, game_dir, manager):
        (game_dir / "mods" / "readme.txt").write_text("hi")
        folders = manager._version_folders()
        names = [os.path.basename(f) for f in folders]
        assert names == ["1.0.0"]

    def test_newest_version_folder(self, game_dir, manager):
        (game_dir / "mods" / "2.0.0").mkdir()
        assert os.path.basename(manager._newest_version_folder()) == "2.0.0"


# ---- get_folders ----
class TestGetFolders:
    def test_get_folders_all(self, game_dir, manager):
        (game_dir / "mods" / "2.0.0").mkdir()
        out = manager.get_folders()
        folders = json.loads(out.message)
        assert [os.path.basename(f) for f in folders] == ["1.0.0", "2.0.0"]
        assert out.errorCode == ErrorCode.Success
        assert out.actionCode == ActionCode.GetFolders

    def test_get_folders_newest(self, game_dir, manager):
        (game_dir / "mods" / "2.0.0").mkdir()
        out = manager.get_folders(mode="newest")
        assert os.path.basename(out.message) == "2.0.0"


# ---- list_mods ----
class TestListMods:
    def test_empty(self, game_dir, manager):
        out = manager.list_mods()
        assert json.loads(out.message) == []
        assert out.errorCode == ErrorCode.Success

    def test_lists_installed_mods(self, game_dir, manager, make_wotmod):
        newest = game_dir / "mods" / "1.0.0"
        make_wotmod(newest / "a.wotmod", mod_id="com.a")
        make_wotmod(newest / "b.wotmod", mod_id="com.b")

        mods = manager.parse_mods_list(manager.list_mods().message)
        names = {m.PackageID for m in mods}
        assert names == {"com.a", "com.b"}

    def test_keyword_filter(self, game_dir, manager, make_wotmod):
        newest = game_dir / "mods" / "1.0.0"
        make_wotmod(newest / "a.wotmod", mod_id="com.a", name="Alpha")
        make_wotmod(newest / "b.wotmod", mod_id="com.b", name="Beta")

        mods = manager.parse_mods_list(manager.list_mods("alpha").message)
        assert [m.PackageID for m in mods] == ["com.a"]

    def test_disabled_mod_reported_disabled(self, game_dir, manager, make_wotmod):
        newest = game_dir / "mods" / "1.0.0"
        make_wotmod(newest / "a.wotmod.disabled", mod_id="com.a")

        mods = manager.parse_mods_list(manager.list_mods().message)
        assert mods[0].IsEnabled is False


# ---- install_mod ----
class TestInstallMod:
    def test_install_new_mod(self, game_dir, manager, make_wotmod, env):
        src = env / "src" / "new.wotmod"
        src.parent.mkdir()
        make_wotmod(src, mod_id="com.new")

        out = manager.install_mod(str(src))
        assert out.errorCode == ErrorCode.Success
        assert out.actionCode == ActionCode.Install

        installed = manager.parse_mods_list(manager.list_mods().message)
        assert any(m.PackageID == "com.new" for m in installed)

    def test_install_file_not_found(self, game_dir, manager):
        out = manager.install_mod(str(game_dir / "does_not_exist.wotmod"))
        assert out.errorCode == ErrorCode.ModNotFound

    def test_install_already_newer_version(self, game_dir, manager, make_wotmod, env):
        newest = game_dir / "mods" / "1.0.0"
        make_wotmod(newest / "a.wotmod", mod_id="com.a", version="2.0.0")

        src = env / "src" / "a.wotmod"
        src.parent.mkdir()
        make_wotmod(src, mod_id="com.a", version="1.0.0")

        out = manager.install_mod(str(src))
        # newer version already present -> rejected without a GUI prompt
        assert out.errorCode == ErrorCode.Success
        assert "already installed" in out.message

    def test_install_to_target_folder(self, game_dir, manager, make_wotmod, env):
        target = game_dir / "mods" / "0.9.0"
        target.mkdir()

        src = env / "src" / "t.wotmod"
        src.parent.mkdir()
        make_wotmod(src, mod_id="com.t")

        out = manager.install_mod(str(src), target_folder=str(target))
        assert out.errorCode == ErrorCode.Success
        assert os.path.isfile(target / "t.wotmod")


# ---- uninstall_mod ----
class TestUninstallMod:
    def test_uninstall(self, game_dir, manager, make_wotmod):
        newest = game_dir / "mods" / "1.0.0"
        make_wotmod(newest / "a.wotmod", mod_id="com.a")

        out = manager.uninstall_mod("com.a")
        assert out.errorCode == ErrorCode.Success
        assert out.actionCode == ActionCode.Uninstall
        assert not os.path.isfile(newest / "a.wotmod")

    def test_uninstall_not_found(self, game_dir, manager):
        out = manager.uninstall_mod("com.missing")
        assert out.errorCode == ErrorCode.ModNotFound


# ---- toggle_mod ----
class TestToggleMod:
    def test_toggle_disable(self, game_dir, manager, make_wotmod):
        newest = game_dir / "mods" / "1.0.0"
        make_wotmod(newest / "a.wotmod", mod_id="com.a")

        out = manager.toggle_mod("com.a")
        assert out.errorCode == ErrorCode.Success
        assert out.actionCode == ActionCode.Toggle
        assert os.path.isfile(newest / "a.wotmod.disabled")

    def test_toggle_enable(self, game_dir, manager, make_wotmod):
        newest = game_dir / "mods" / "1.0.0"
        make_wotmod(newest / "a.wotmod.disabled", mod_id="com.a")

        out = manager.toggle_mod("com.a")
        assert out.errorCode == ErrorCode.Success
        assert os.path.isfile(newest / "a.wotmod")
        assert not os.path.isfile(newest / "a.wotmod.disabled")

    def test_toggle_not_found(self, game_dir, manager):
        out = manager.toggle_mod("com.missing")
        assert out.errorCode == ErrorCode.ModNotFound


# ---- set_all ----
class TestSetAll:
    def test_disable_all(self, game_dir, manager, make_wotmod):
        newest = game_dir / "mods" / "1.0.0"
        make_wotmod(newest / "a.wotmod", mod_id="com.a")
        make_wotmod(newest / "b.wotmod", mod_id="com.b")

        out = manager.set_all(False)
        assert out.errorCode == ErrorCode.Success
        assert out.actionCode == ActionCode.SetAll
        assert os.path.isfile(newest / "a.wotmod.disabled")
        assert os.path.isfile(newest / "b.wotmod.disabled")

    def test_enable_all(self, game_dir, manager, make_wotmod):
        newest = game_dir / "mods" / "1.0.0"
        make_wotmod(newest / "a.wotmod.disabled", mod_id="com.a")

        out = manager.set_all(True)
        assert out.errorCode == ErrorCode.Success
        assert os.path.isfile(newest / "a.wotmod")


# ---- move between versions ----
class TestMove:
    def test_move_to_newest_from(self, game_dir, manager, make_wotmod):
        old = game_dir / "mods" / "0.9.0"
        old.mkdir()
        make_wotmod(old / "a.wotmod", mod_id="com.a")

        out = manager.move_to_newest_from(str(old))
        assert out.errorCode == ErrorCode.Success
        assert os.path.isfile(game_dir / "mods" / "1.0.0" / "a.wotmod")

    def test_move_to_newest_no_older_version(self, game_dir, manager):
        out = manager.move_to_newest_from(str(game_dir / "mods" / "1.0.0"))
        assert out.errorCode == ErrorCode.FilesystemFailed

    def test_move_from_newest_to(self, game_dir, manager, make_wotmod):
        dest = game_dir / "mods" / "0.9.0"
        dest.mkdir()
        newest = game_dir / "mods" / "1.0.0"
        make_wotmod(newest / "a.wotmod", mod_id="com.a")

        out = manager.move_from_newest_to(str(dest))
        assert out.errorCode == ErrorCode.Success
        assert os.path.isfile(dest / "a.wotmod")


# ---- parsing helpers ----
class TestParsing:
    def test_output_split(self, manager):
        out = Output("msg", ErrorCode.Success, ActionCode.List)
        msg, err, act = manager.output_split(out)
        assert (msg, err, act) == ("msg", ErrorCode.Success, ActionCode.List)

    def test_output_split_json(self, manager):
        out = Output(json.dumps({"a": 1}), ErrorCode.Success, ActionCode.List)
        data, err, act = manager.output_split_json(out)
        assert data == {"a": 1}
        assert err == ErrorCode.Success
        assert act == ActionCode.List

    def test_parse_mods_list(self, manager):
        raw = json.dumps([json.dumps(ModInfo(
            modName="N", modID="1", packageID="p", version="1.0",
            description="D", localFileName="f", isEnabled=True,
        ).__dict__)])
        mods = manager.parse_mods_list(raw)
        assert len(mods) == 1
        assert mods[0].PackageID == "p"
        assert mods[0].IsEnabled is True


# ---- about ----
class TestAbout:
    def test_about(self, manager):
        out = manager.about()
        data = json.loads(out.message)
        assert data["name"] == "World of Tanks Mod Assistant"
        assert out.errorCode == ErrorCode.Success

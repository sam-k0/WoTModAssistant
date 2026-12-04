import os
import xml.etree.ElementTree as ET
import zipfile

import pytest

import wgmodbrowser
from wgmodbrowser import DownloadDialog


def _make_wotmod(path, meta_xml: str):
    """Write a .wotmod (zip) containing the given meta.xml."""
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("meta.xml", meta_xml)
    return str(path)


def _read_wgid_elements(zip_path: str):
    """Return all <wgid> elements from the meta.xml inside a .wotmod."""
    with zipfile.ZipFile(zip_path) as zf:
        xml = zf.read("meta.xml").decode("utf-8")
    root = ET.fromstring(xml)
    return root.findall("wgid")


def _make_dialog(tmp_path, mod_name="Test Mod", modid=42):
    """A DownloadDialog wired to the given mod (no real manager needed)."""
    return DownloadDialog(
        download_url="https://example.com/test.wotmod",
        mod_name=mod_name,
        game_version="1.0",
        author="tester",
        modid=modid,
        manager=None,
    )


META_NO_WGID = (
    '<?xml version="1.0" encoding="UTF-8"?>'
    "<mod>"
    "  <name>Test Mod</name>"
    "  <version>1.0.0</version>"
    "  <id>com.test.mod</id>"
    "</mod>"
)

META_WITH_WGID = (
    '<?xml version="1.0" encoding="UTF-8"?>'
    "<mod>"
    "  <name>Test Mod</name>"
    "  <version>1.0.0</version>"
    "  <id>com.test.mod</id>"
    "  <wgid>999</wgid>"
    "</mod>"
)


class TestInjectWgmodidToMeta:
    def test_adds_wgid_when_missing(self, qapp, env, tmp_path):
        src = _make_wotmod(tmp_path / "mod.wotmod", META_NO_WGID)
        dialog = _make_dialog(tmp_path, modid=42)

        dialog.inject_wgmodid_to_meta(src)

        wgid_elements = _read_wgid_elements(src)
        assert len(wgid_elements) == 1
        assert wgid_elements[0].text == "42"

    def test_updates_existing_wgid(self, qapp, env, tmp_path):
        src = _make_wotmod(tmp_path / "mod.wotmod", META_WITH_WGID)
        dialog = _make_dialog(tmp_path, modid=42)

        dialog.inject_wgmodid_to_meta(src)

        wgid_elements = _read_wgid_elements(src)
        # the existing element is updated, not duplicated
        assert len(wgid_elements) == 1
        assert wgid_elements[0].text == "42"

    def test_missing_meta_xml_raises(self, qapp, env, tmp_path):
        # zip without a meta.xml
        src = tmp_path / "nometa.wotmod"
        with zipfile.ZipFile(src, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("somefile.txt", "no meta here")

        dialog = _make_dialog(tmp_path)
        with pytest.raises(FileNotFoundError, match="Failed to add mod ID"):
            dialog.inject_wgmodid_to_meta(str(src))


class TestInjectWgmodidToAllMeta:
    def test_injects_into_all_wotmods(self, qapp, env, tmp_path):
        a = _make_wotmod(tmp_path / "a.wotmod", META_NO_WGID)
        b = _make_wotmod(tmp_path / "b.wotmod", META_WITH_WGID)
        dialog = _make_dialog(tmp_path, modid=7)

        dialog.inject_wgmodid_to_all_meta(str(tmp_path))

        for path in (a, b):
            wgid_elements = _read_wgid_elements(path)
            assert len(wgid_elements) == 1
            assert wgid_elements[0].text == "7"

    def test_missing_meta_xml_raises(self, qapp, env, tmp_path):
        src = tmp_path / "nometa.wotmod"
        with zipfile.ZipFile(src, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("somefile.txt", "no meta here")

        dialog = _make_dialog(tmp_path)
        with pytest.raises(FileNotFoundError, match="Failed to add mod ID"):
            dialog.inject_wgmodid_to_all_meta(str(tmp_path))

    def test_ignores_non_wotmod_files(self, qapp, env, tmp_path):
        _make_wotmod(tmp_path / "a.wotmod", META_NO_WGID)
        (tmp_path / "readme.txt").write_text("not a mod")
        dialog = _make_dialog(tmp_path, modid=7)

        # should not raise
        dialog.inject_wgmodid_to_all_meta(str(tmp_path))

        wgid_elements = _read_wgid_elements(str(tmp_path / "a.wotmod"))
        assert len(wgid_elements) == 1
        assert wgid_elements[0].text == "7"

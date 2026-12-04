from modcore.mod import ModInfo

XML_FULL = (
    '<?xml version="1.0" encoding="UTF-8"?>'
    "<mod>"
    "  <name>Great Mod</name>"
    "  <version>2.1.0</version>"
    "  <id>com.example.great</id>"
    "  <description>A great mod</description>"
    "  <wgid>4242</wgid>"
    "</mod>"
)

XML_PARTIAL = (
    '<?xml version="1.0" encoding="UTF-8"?>'
    "<mod>"
    "  <name>Partial</name>"
    "  <version>0.9</version>"
    "</mod>"
)


class TestModInfoConstructor:
    def test_defaults(self):
        mod = ModInfo()
        assert mod.ModName == "unknown"
        assert mod.ModID == "unknown"
        assert mod.PackageID == "unknown"
        assert mod.Version == "0.0"
        assert mod.Description == ""
        assert mod.LocalFileName == "unknown"
        assert mod.IsEnabled is False

    def test_explicit_values(self):
        mod = ModInfo(
            modName="Name",
            modID="42",
            packageID="com.x",
            version="1.0",
            description="desc",
            localFileName="file.wotmod",
            isEnabled=True,
        )
        assert mod.ModName == "Name"
        assert mod.ModID == "42"
        assert mod.PackageID == "com.x"
        assert mod.Version == "1.0"
        assert mod.Description == "desc"
        assert mod.LocalFileName == "file.wotmod"
        assert mod.IsEnabled is True


class TestModInfoFromXml:
    def test_full_xml_overrides_defaults(self):
        mod = ModInfo(xmlstr=XML_FULL)
        assert mod.ModName == "Great Mod"
        assert mod.Version == "2.1.0"
        assert mod.PackageID == "com.example.great"
        assert mod.Description == "A great mod"
        assert mod.ModID == "4242"

    def test_partial_xml_keeps_defaults_for_missing_keys(self):
        mod = ModInfo(xmlstr=XML_PARTIAL)
        assert mod.ModName == "Partial"
        assert mod.Version == "0.9"
        # keys not present in the XML keep their defaults
        assert mod.PackageID == "unknown"
        assert mod.ModID == "unknown"
        assert mod.Description == ""

    def test_explicit_values_overridden_by_xml(self):
        mod = ModInfo(modName="Old", version="0.1", xmlstr=XML_FULL)
        assert mod.ModName == "Great Mod"
        assert mod.Version == "2.1.0"

    def test_invalid_xml_keeps_defaults(self, capsys):
        mod = ModInfo(modName="Safe", xmlstr="not <valid> xml")
        assert mod.ModName == "Safe"
        assert mod.Version == "0.0"
        captured = capsys.readouterr()
        assert "Error parsing xml" in captured.out


class TestModInfoStr:
    def test_str_contains_all_fields(self):
        mod = ModInfo(
            modName="N", modID="1", packageID="p", version="1.0",
            description="D", localFileName="f", isEnabled=True,
        )
        s = str(mod)
        assert "N" in s
        assert "1.0" in s
        assert "p" in s
        assert "True" in s

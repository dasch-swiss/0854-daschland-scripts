import copy
import json
import re
from pathlib import Path
from typing import Any

import pytest
from lxml import etree

from src.demo_upload import config, playground
from src.demo_upload.errors import DemoUploadError

DASCHLAND_JSON = Path("data/output/daschland.json")
DASCHLAND_XML = Path("data/output/data_daschland.xml")


def _source_project() -> dict[str, Any]:
    return {
        "project": {
            "shortcode": "0854",
            "shortname": "daschland",
            "longname": "Alice in DaSCHland",
            "descriptions": {"en": "Alice", "de": "Alice"},
            "users": [
                {"username": "Alice", "email": "alice@dasch.swiss", "password": None, "projects": [":member"]},
                {
                    "username": "daschlandAdmin",
                    "email": "daschland@admin.dasch.swiss",
                    "givenName": "DaSCHland",
                    "familyName": "Admin",
                    "password": None,
                    "lang": "en",
                    "status": True,
                    "projects": [":admin", ":member"],
                },
            ],
            "ontologies": [{"name": "daschland"}],
        }
    }


def test_derive_project_json_sets_identity() -> None:
    project = playground.derive_project_json(_source_project())["project"]
    assert project["shortcode"] == "0802"
    assert project["shortname"] == "playground"
    assert project["longname"] == "DSP Playground"
    assert project["descriptions"] == {"en": config.PLAYGROUND_DESCRIPTION_EN}


def test_derive_project_json_replaces_admin_user() -> None:
    users = playground.derive_project_json(_source_project())["project"]["users"]
    assert [u["email"] for u in users] == ["alice@dasch.swiss", "playground@admin.dasch.swiss"]
    admin = users[1]
    assert admin["username"] == "playgroundAdmin"
    assert admin["password"] is None
    assert admin["projects"] == [":admin", ":member"]


def test_derive_project_json_keeps_ontologies() -> None:
    derived = playground.derive_project_json(_source_project())
    assert derived["project"]["ontologies"] == [{"name": "daschland"}]


def test_derive_project_json_does_not_mutate_source() -> None:
    source = _source_project()
    original = copy.deepcopy(source)
    playground.derive_project_json(source)
    assert source == original


def test_derive_project_json_without_daschland_admin_raises() -> None:
    source = _source_project()
    source["project"]["users"] = source["project"]["users"][:1]
    with pytest.raises(DemoUploadError, match=re.escape("daschland@admin.dasch.swiss")):
        playground.derive_project_json(source)


def test_derive_project_json_from_real_file() -> None:
    source = json.loads(DASCHLAND_JSON.read_text(encoding="utf-8"))
    derived = playground.derive_project_json(source)
    assert derived["project"]["shortcode"] == "0802"
    assert derived["project"]["ontologies"] == source["project"]["ontologies"]


def test_derive_data_xml(tmp_path: Path) -> None:
    target = tmp_path / "data_playground.xml"
    playground.derive_data_xml(DASCHLAND_XML, target)
    source_root = etree.parse(DASCHLAND_XML).getroot()
    derived_root = etree.parse(target).getroot()
    assert derived_root.get("shortcode") == "0802"
    assert derived_root.get("default-ontology") == "daschland"
    assert len(derived_root) == len(source_root)


def test_write_playground_files(tmp_path: Path) -> None:
    json_path, xml_path = playground.write_playground_files(tmp_path / "out")
    assert json.loads(json_path.read_text(encoding="utf-8"))["project"]["shortcode"] == "0802"
    assert etree.parse(xml_path).getroot().get("shortcode") == "0802"

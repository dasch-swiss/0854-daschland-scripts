"""Derive the DSP Playground (0802) project files from the Alice in DaSCHland (0854) files.

The playground holds the same data model and data as Alice in DaSCHland.
Only the project identity differs: shortcode, shortname, longname, description, and the project admin account.
"""

import copy
import json
from pathlib import Path
from typing import Any

from lxml import etree

from src.demo_upload import config
from src.demo_upload.errors import DemoUploadError


def derive_project_json(source: dict[str, Any]) -> dict[str, Any]:
    """Return a copy of the Alice project definition with the playground identity."""
    derived = copy.deepcopy(source)
    project = derived["project"]
    project["shortcode"] = config.PLAYGROUND_SHORTCODE
    project["shortname"] = config.PLAYGROUND_SHORTNAME
    project["longname"] = config.PLAYGROUND_LONGNAME
    project["descriptions"] = {"en": config.PLAYGROUND_DESCRIPTION_EN}
    project["users"] = _replace_admin_user(project.get("users", []))
    return derived


def _replace_admin_user(users: list[dict[str, Any]]) -> list[dict[str, Any]]:
    emails = [user.get("email") for user in users]
    if config.DASCHLAND_ADMIN_EMAIL not in emails:
        raise DemoUploadError(
            f"The project definition has no user {config.DASCHLAND_ADMIN_EMAIL}, "
            f"so the playground admin cannot be derived from it."
        )
    index = emails.index(config.DASCHLAND_ADMIN_EMAIL)
    admin = dict(users[index])
    admin["username"] = config.PLAYGROUND_ADMIN_USERNAME
    admin["email"] = config.PLAYGROUND_ADMIN_EMAIL
    admin["givenName"] = config.PLAYGROUND_ADMIN_GIVEN_NAME
    admin["password"] = None
    return [*users[:index], admin, *users[index + 1 :]]


def derive_data_xml(source: Path, target: Path) -> None:
    """Write a copy of the Alice data XML that targets the playground project."""
    tree = etree.parse(source)
    tree.getroot().set("shortcode", config.PLAYGROUND_SHORTCODE)
    tree.write(target, xml_declaration=True, encoding="UTF-8")


def write_playground_files(out_dir: Path) -> tuple[Path, Path]:
    """Write the playground project definition and data XML into out_dir, and return their paths."""
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "playground.json"
    xml_path = out_dir / "data_playground.xml"
    source = json.loads(Path(config.DASCHLAND_JSON).read_text(encoding="utf-8"))
    json_path.write_text(json.dumps(derive_project_json(source), ensure_ascii=False, indent=4), encoding="utf-8")
    derive_data_xml(Path(config.DASCHLAND_XML), xml_path)
    return json_path, xml_path

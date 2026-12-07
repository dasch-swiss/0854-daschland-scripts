import sys
from pathlib import Path

import pytest

from src.demo_upload import __main__ as cli
from src.demo_upload import dsp_admin


def test_erase_uses_given_shortcode(monkeypatch: pytest.MonkeyPatch) -> None:
    erased: list[str] = []
    monkeypatch.setenv("DASCH_USER_PW_PROD", "secret")
    monkeypatch.setattr(dsp_admin, "authenticate", lambda _password: "token")
    monkeypatch.setattr(dsp_admin, "erase_project", lambda _token, *, shortcode: erased.append(shortcode))
    monkeypatch.setattr(sys, "argv", ["demo_upload", "--shortcode", "0802", "erase"])
    cli.main()
    assert erased == ["0802"]


def test_erase_defaults_to_daschland(monkeypatch: pytest.MonkeyPatch) -> None:
    erased: list[str] = []
    monkeypatch.setenv("DASCH_USER_PW_PROD", "secret")
    monkeypatch.setattr(dsp_admin, "authenticate", lambda _password: "token")
    monkeypatch.setattr(dsp_admin, "erase_project", lambda _token, *, shortcode: erased.append(shortcode))
    monkeypatch.setattr(sys, "argv", ["demo_upload", "erase"])
    cli.main()
    assert erased == ["0854"]


def test_derive_playground_writes_files(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    monkeypatch.setattr(sys, "argv", ["demo_upload", "derive-playground", "--out-dir", str(out_dir)])
    cli.main()
    assert sorted(p.name for p in out_dir.iterdir()) == ["data_playground.xml", "playground.json"]


def test_project_url_uses_given_shortcode(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setattr(dsp_admin, "fetch_project_url", lambda *, shortcode: f"https://app/{shortcode}")
    monkeypatch.setattr(sys, "argv", ["demo_upload", "--shortcode", "0802", "project-url"])
    cli.main()
    assert capsys.readouterr().out.strip() == "https://app/0802"

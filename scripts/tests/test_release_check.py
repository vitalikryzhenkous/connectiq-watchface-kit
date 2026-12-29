"""Tests for scripts/release_check.py. Run: python3 -m pytest scripts/tests -q"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[2]
FACE = "templates/n3on-terminal"


@pytest.fixture
def kit(tmp_path):
    """The parts of the kit the gate needs, copied outside git."""
    root = tmp_path / "kit"
    skip = shutil.ignore_patterns("bin", "__pycache__", "tests")
    shutil.copytree(REPO / FACE, root / FACE, ignore=skip)
    shutil.copytree(REPO / "scripts", root / "scripts", ignore=skip)
    shutil.copy(REPO / ".gitignore", root)
    (root / "mcp").mkdir()
    shutil.copy(REPO / "mcp" / "devices.json", root / "mcp")
    return root


def run(kit):
    out = subprocess.run([sys.executable, str(kit / "scripts/release_check.py"), str(kit / FACE), "--json"],
                         capture_output=True, text=True).stdout
    return json.loads(out)


def status(report, check):
    return {r["status"] for r in report["results"] if r["check"] == check}


def message(report, check):
    return " ".join(r["msg"] for r in report["results"] if r["check"] == check)


def git(kit, *args):
    subprocess.run(["git", "-C", str(kit), "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
                   check=True, capture_output=True)


def test_outside_git_is_not_reported_as_clean(kit):
    r = run(kit)
    assert status(r, "git") == {"WARN"}
    assert status(r, "secrets") == {"PASS"}
    assert "tracked" not in message(r, "secrets")
    assert r["ok"] is True


def test_outside_git_finds_key_on_disk(kit):
    (kit / "developer_key").write_bytes(b"\x30\x82")
    r = run(kit)
    assert status(r, "secrets") == {"WARN"}
    assert "developer_key" in message(r, "secrets")


def test_in_git_tracked_key_fails_and_ignored_does_not(kit):
    git(kit, "init", "-q")
    git(kit, "add", ".")
    git(kit, "commit", "-qm", "x")
    assert status(run(kit), "git") == {"PASS"}
    (kit / "developer_key").write_bytes(b"\x30\x82")
    r = run(kit)
    assert status(r, "secrets") == {"PASS"}  # ignored by git: never published
    git(kit, "add", "-f", "developer_key")
    r = run(kit)
    assert status(r, "secrets") == {"FAIL"} and r["ok"] is False


def test_translations_pass(kit):
    r = run(kit)
    assert status(r, "languages") == {"PASS"}
    assert all(lang in message(r, "languages") for lang in ("deu", "pol", "ukr"))


def test_translation_problems(kit):
    p = kit / FACE / "resources-pol/strings/strings.xml"
    text = p.read_text(encoding="utf-8")
    p.write_text(text.replace('id="ThemeTitle"', 'id="ThemeTitel"'), encoding="utf-8")
    man = kit / FACE / "manifest.xml"
    man.write_text(man.read_text().replace("<iq:language>deu</iq:language>", ""))
    r = run(kit)
    assert status(r, "languages") == {"FAIL", "WARN"}
    msg = message(r, "languages")
    assert "ThemeTitel" in msg and "ThemeTitle" in msg and "deu: not listed" in msg


def test_beta_steps_mention_separate_app_id():
    manual = json.loads(subprocess.run(
        [sys.executable, str(REPO / "scripts/release_check.py"), str(REPO / FACE), "--json"],
        capture_output=True, text=True).stdout)["manual"]
    assert any("Beta App" in m and "app id" in m for m in manual)
    assert any("production app id back" in m for m in manual)

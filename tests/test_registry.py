"""Root tests for xylos-llm-apps.

Run from the repo root: python -m pytest -q
No Ollama server is needed for any test here.
"""

import ast
import importlib.util
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)

import pytest


def load_registry():
    with open(os.path.join(ROOT, "apps.json"), encoding="utf-8") as f:
        return json.load(f)


def test_registry_is_valid():
    registry = load_registry()
    assert "apps" in registry
    apps = registry["apps"]
    assert len(apps) >= 1

    ids = [a["id"] for a in apps]
    assert len(ids) == len(set(ids)), "duplicate app id in apps.json"
    for entry in apps:
        for key in ("id", "name", "description", "folder", "tags", "requires_model"):
            assert key in entry, "missing key %s in %s" % (key, entry.get("id"))
        assert entry["folder"] == "apps/" + entry["id"]
        folder = os.path.join(ROOT, entry["folder"])
        assert os.path.isdir(folder), "folder missing: " + entry["folder"]
        assert entry["tags"], "tags must not be empty"
        assert entry["requires_model"], "requires_model must not be empty"


def test_registry_matches_folders_on_disk():
    registry = load_registry()
    listed = {a["folder"] for a in registry["apps"]}
    apps_dir = os.path.join(ROOT, "apps")
    on_disk = {
        "apps/" + name
        for name in os.listdir(apps_dir)
        if os.path.isdir(os.path.join(apps_dir, name))
    }
    assert listed == on_disk, (
        "registry out of sync with disk. Listed but missing: %s. "
        "On disk but unlisted: %s." % (listed - on_disk, on_disk - listed)
    )


def test_readme_table_matches_registry():
    readme = (Path(ROOT) / "README.md").read_text(encoding="utf-8")
    _, header, apps_section = readme.partition("\n## Apps\n")
    assert header, "README is missing the Apps section"
    table = apps_section.split("\n## ", 1)[0]
    rows = [line.split("|")[1:-1] for line in table.splitlines() if line.startswith("|")]
    assert len(rows) >= 2, "README Apps section is missing its table"
    assert [cell.strip() for cell in rows[0]][:3] == ["App", "What it does", "Folder"]

    actual = Counter()
    for row in rows[2:]:
        assert len(row) == len(rows[0]), "unexpected README app row: %s" % row
        name, folder = row[0].strip(), row[2].strip().strip("`")
        actual[name, folder] += 1

    expected = Counter((app["name"], app["folder"]) for app in load_registry()["apps"])
    missing = list((expected - actual).elements())
    unexpected = list((actual - expected).elements())
    assert actual == expected, (
        "README Apps table is out of sync with apps.json. "
        "Missing: %s. Unexpected: %s." % (missing, unexpected)
    )


def test_each_app_has_required_files():
    registry = load_registry()
    for entry in registry["apps"]:
        folder = os.path.join(ROOT, entry["folder"])
        test_file = "test_" + entry["id"].replace("-", "_") + ".py"
        for name in ("app.py", "requirements.txt", "README.md", ".env.example", test_file):
            path = os.path.join(folder, name)
            assert os.path.isfile(path), "missing %s in %s" % (name, entry["folder"])


def test_requirements_are_pinned():
    registry = load_registry()
    for entry in registry["apps"]:
        path = os.path.join(ROOT, entry["folder"], "requirements.txt")
        with open(path, encoding="utf-8") as f:
            lines = [ln.strip() for ln in f if ln.strip() and not ln.startswith("#")]
        assert lines, "empty requirements.txt in " + entry["folder"]
        for line in lines:
            assert "==" in line, (
                "unpinned dependency %r in %s (pin with ==)"
                % (line, entry["folder"])
            )


def test_no_em_or_en_dash_in_repo_text():
    for dirpath, _dirnames, filenames in os.walk(ROOT):
        if ".venv" in dirpath or "__pycache__" in dirpath:
            continue
        for name in filenames:
            if not name.endswith((".md", ".py", ".json", ".toml", ".txt", ".yml")):
                continue
            path = os.path.join(dirpath, name)
            with open(path, encoding="utf-8", errors="ignore") as f:
                content = f.read()
            assert "\u2014" not in content, "em dash in " + path
            assert "\u2013" not in content, "en dash in " + path


def test_each_app_module_imports_and_smokes():
    registry = load_registry()
    for entry in registry["apps"]:
        app_path = os.path.join(ROOT, entry["folder"], "app.py")
        spec = importlib.util.spec_from_file_location(
            "app_" + entry["id"].replace("-", "_"), app_path
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        assert callable(getattr(module, "smoke_check", None)), (
            entry["id"] + " has no smoke_check()"
        )
        assert callable(getattr(module, "main", None)), (
            entry["id"] + " has no main()"
        )
        assert module.smoke_check() is True


def test_each_app_py_parses_cleanly():
    registry = load_registry()
    for entry in registry["apps"]:
        app_path = os.path.join(ROOT, entry["folder"], "app.py")
        with open(app_path, encoding="utf-8") as f:
            ast.parse(f.read(), filename=app_path)


def test_streamlit_importable():
    pytest.importorskip("streamlit")


def test_client_smoke_check():
    from xylos_llm.client import smoke_check

    assert smoke_check() is True


def test_client_is_unavailable_without_server():
    from xylos_llm.client import OllamaClient

    client = OllamaClient(base_url="http://127.0.0.1:1", timeout=2)
    assert client.is_available() is False
    assert client.list_models() == []

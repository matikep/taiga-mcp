"""Offline checks: run with `uv run --with pytest pytest`."""
import asyncio

import pytest

import taiga_mcp


def test_registers_tools():
    names = {t.name for t in asyncio.run(taiga_mcp.mcp.list_tools())}
    assert {"list_projects", "create_userstory", "update_userstory", "taiga_get"} <= names


@pytest.mark.parametrize("url", ["https://t.example.org", "https://t.example.org/", "https://t.example.org/api/v1"])
def test_base_appends_api_path(monkeypatch, url):
    monkeypatch.setenv("TAIGA_URL", url)
    assert taiga_mcp._base() == "https://t.example.org/api/v1"


def test_missing_credentials_is_clear(monkeypatch):
    for var in ("TAIGA_USER", "TAIGA_PASS", "TAIGA_TOKEN"):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setattr(taiga_mcp, "_token", None)
    with pytest.raises(RuntimeError, match="TAIGA_USER"):
        taiga_mcp._login()


def test_static_token_used_without_login(monkeypatch):
    monkeypatch.setenv("TAIGA_TOKEN", "abc")
    monkeypatch.setattr(taiga_mcp, "_token", None)
    assert taiga_mcp._login() == "abc"
    with pytest.raises(RuntimeError, match="vencido"):
        taiga_mcp._login(force=True)


def test_brief_flattens_story():
    us = {"ref": 7, "subject": "x", "status_extra_info": {"name": "New"},
          "assigned_to_extra_info": None, "tags": [["a", None], "b"]}
    assert taiga_mcp._brief(us) == {"ref": 7, "subject": "x", "status": "New",
                                    "assigned_to": None, "tags": ["a", "b"], "due_date": None}

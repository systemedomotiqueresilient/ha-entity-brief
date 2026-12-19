"""Garde commune à tous les tests."""

from __future__ import annotations

# --- Aucun accès disque sur la boucle principale (leçon de la revue du catalogue, 2026-12-18) ---
# Chaque test échoue si le code de l'intégration (hors socle copié hub_sdr) appelle stat, lstat,
# listdir, scandir, access ou open depuis la boucle d'événements. Un appel direct fait par un
# test (fonction synchrone appelée telle quelle) n'est pas compté.
import asyncio as _asyncio
import builtins as _builtins
import os as _os
import sys as _sys

import pytest

_LOOP_IO_NAMES = ("stat", "lstat", "listdir", "scandir", "access")


def _loop_io_caller() -> str | None:
    try:
        _asyncio.get_running_loop()
    except RuntimeError:
        return None
    frame = _sys._getframe(2)
    while frame:
        name = frame.f_code.co_filename
        if "/coverage/" in name:
            return None  # outil de mesure de couverture, pas le code de l'intégration
        if "custom_components" in name and "/tests/" not in name and "hub_sdr" not in name:
            caller = frame
            while caller and "custom_components" in caller.f_code.co_filename \
                    and "/tests/" not in caller.f_code.co_filename:
                caller = caller.f_back
            if caller and "/tests/" in caller.f_code.co_filename:
                return None  # appel direct d'un test
            return f"{name.split('custom_components/')[1]}:{frame.f_lineno} {frame.f_code.co_name}"
        frame = frame.f_back
    return None


@pytest.fixture(autouse=True)
def no_disk_access_in_event_loop(monkeypatch: pytest.MonkeyPatch):
    hits: list[str] = []

    def wrap(name, func):
        def wrapper(*args, **kwargs):
            if (where := _loop_io_caller()) is not None:
                hits.append(f"{name} : {where}")
            return func(*args, **kwargs)
        return wrapper

    for name in _LOOP_IO_NAMES:
        monkeypatch.setattr(_os, name, wrap(name, getattr(_os, name)))
    monkeypatch.setattr(_builtins, "open", wrap("open", _builtins.open))
    yield
    assert not hits, "Accès disque sur la boucle d'événements : " + ", ".join(sorted(set(hits)))

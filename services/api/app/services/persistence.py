from __future__ import annotations

from pathlib import Path

from core.persistence import PersistenceStore


def build_persistence_store(state_path: Path) -> PersistenceStore:
    return PersistenceStore(state_path)

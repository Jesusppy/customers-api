from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app import main
from app.database import get_db


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    # El lifespan y las peticiones deben usar la misma base en memoria.
    monkeypatch.setattr(main, "engine", engine)

    def override_get_db() -> Iterator[Session]:
        with Session(engine, expire_on_commit=False) as db:
            yield db

    monkeypatch.setitem(main.app.dependency_overrides, get_db, override_get_db)
    with TestClient(main.app) as test_client:
        yield test_client

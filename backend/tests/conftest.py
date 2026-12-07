import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest
from fastapi.testclient import TestClient

os.environ.setdefault("GROQ_API_KEY", "test_dummy_key")

from app.main import app
from app.database.connection import get_connection, get_db, init_db
import app.services.vector_store as vector_store


@pytest.fixture(scope="function")
def db_session(tmp_path, monkeypatch):
    # Isolate FAISS index per test so real company_knowledge.faiss is untouched
    test_index_path = tmp_path / "test_company_knowledge.faiss"
    if hasattr(vector_store, "INDEX_PATH"):
        monkeypatch.setattr(vector_store, "INDEX_PATH", test_index_path)
    if hasattr(vector_store, "_index"):
        monkeypatch.setattr(vector_store, "_index", None)

    # Isolate SQLite database per test inside pytest's tmp_path
    test_db_path = tmp_path / "test_company_knowledge.db"
    init_db(test_db_path)
    conn = get_connection(test_db_path)
    try:
        yield conn
    finally:
        conn.close()


@pytest.fixture(scope="function")
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
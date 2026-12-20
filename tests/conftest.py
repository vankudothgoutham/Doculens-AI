import pytest
import backend.main as backend

@pytest.fixture(autouse=True)
def isolated_storage(tmp_path, monkeypatch):
    uploads = tmp_path / "uploads"
    uploads.mkdir()
    monkeypatch.setattr(backend, "STORE", uploads)
    monkeypatch.setattr(backend, "DB", tmp_path / "test.db")
    backend.initialize_database()

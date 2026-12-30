import pytest

from fastapi_cache.backends.inmemory import InMemoryBackend


@pytest.mark.anyio()
async def test_clear_expired(monkeypatch: pytest.MonkeyPatch) -> None:
    backend = InMemoryBackend()
    monkeypatch.setattr(backend, "_store", {})
    monkeypatch.setattr(InMemoryBackend, "_now", 100)
    await backend.set("old", b"a", expire=1)
    await backend.set("other:old", b"b", expire=2)
    await backend.set("boundary", b"c", expire=3)
    await backend.set("live", b"d", expire=4)

    monkeypatch.setattr(InMemoryBackend, "_now", 103)
    assert await backend.clear_expired() == 2
    assert await backend.clear_expired() == 0
    assert await backend.get("old") is None
    assert await backend.get("boundary") == b"c"
    assert await backend.get("live") == b"d"

    monkeypatch.setattr(InMemoryBackend, "_now", 104)
    assert await backend.clear_expired() == 1
    assert await backend.get("live") == b"d"

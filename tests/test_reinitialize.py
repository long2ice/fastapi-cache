from unittest.mock import AsyncMock, Mock

import pytest

from fastapi_cache import Backend, FastAPICache, JsonCoder
from fastapi_cache.coder import PickleCoder
from fastapi_cache.decorator import cache


@pytest.mark.anyio
async def test_cache_defaults_follow_backend_after_reset() -> None:
    @cache()
    async def endpoint() -> str:
        return "value"

    @cache(expire=30, coder=JsonCoder, key_builder=Mock(return_value="fixed"))
    async def fixed() -> str:
        return "value"

    first = AsyncMock(spec=Backend)
    first.get_with_ttl.return_value = (0, None)
    second = AsyncMock(spec=Backend)
    second.get_with_ttl.return_value = (0, None)
    FastAPICache.reset()
    try:
        FastAPICache.init(first, expire=60, key_builder=Mock(return_value="old"))
        await endpoint()
        await fixed()
        first.set.assert_any_await("old", JsonCoder.encode("value"), 60)

        FastAPICache.reset()
        FastAPICache.init(
            second, expire=90, coder=PickleCoder, key_builder=Mock(return_value="new")
        )
        await endpoint()
        await fixed()
        second.set.assert_any_await("fixed", JsonCoder.encode("value"), 30)
        second.set.assert_any_await("new", PickleCoder.encode("value"), 90)
    finally:
        FastAPICache.reset()

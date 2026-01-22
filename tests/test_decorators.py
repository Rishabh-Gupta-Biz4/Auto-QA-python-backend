import asyncio

import pytest

from app.core.utils.decorators import log_execution_time


@log_execution_time
def sync_function():
    return "sync result"


@log_execution_time
async def async_function():
    await asyncio.sleep(0.1)
    return "async result"


def test_sync_decorator():
    result = sync_function()
    assert result == "sync result"


@pytest.mark.asyncio
async def test_async_decorator():
    result = await async_function()
    assert result == "async result"

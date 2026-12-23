"""🔁 на справжній базі: перерол чіпає лише свою відповідь і лише доки вона остання."""

from __future__ import annotations

import contextlib
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest_asyncio

import cogs.chat as chat_mod
from cogs.chat import REROLL_TOO_LATE, ChatCog, ReplyView
from database import Database
from llm.tools import AgentResult
from persona import DEFAULT_PERSONA


@pytest_asyncio.fixture
async def cog(tmp_path, monkeypatch):
    db = Database(str(tmp_path / "bot.db"))
    await db.init()
    config = SimpleNamespace(
        web_tools=False,
        persona=DEFAULT_PERSONA,
        lang_guard=False,
        history_token_limit=24000,
        max_tool_iterations=6,
        system_prompt="",
        max_tokens=2048,
        user_cooldown_seconds=0,
    )
    user = SimpleNamespace(id=999, display_name="Котстер")
    cog = ChatCog(SimpleNamespace(db=db, config=config, llm=object(), user=user, zzz_db=None))
    cog._send_reply = AsyncMock()

    async def fake_run_agent(*args, **kwargs):
        return AgentResult(text="нова відповідь")

    monkeypatch.setattr(chat_mod, "run_agent", fake_run_agent)
    yield cog
    await db.close()


def _message():
    channel = SimpleNamespace(id=42, name="general", typing=contextlib.nullcontext)
    return SimpleNamespace(channel=channel, guild=None, author=SimpleNamespace(id=1))


async def _history(cog):
    return [row["content"] for row in await cog.bot.db.get_chat_history(42)]


async def test_reroll_replaces_its_own_answer(cog):
    db = cog.bot.db
    await db.add_chat_message(42, None, "user", "А: питання")
    answer = await db.add_chat_message(42, None, "assistant", "стара відповідь")

    assert await cog.reroll(_message(), answer) is True

    assert await _history(cog) == ["А: питання", "нова відповідь"]
    result = cog._send_reply.await_args.args[1]
    assert await db.delete_if_last(42, result.history_id)  # нову відповідь теж можна переролити


async def test_reroll_refuses_once_the_conversation_moved_on(cog):
    db = cog.bot.db
    await db.add_chat_message(42, None, "user", "А: питання")
    answer = await db.add_chat_message(42, None, "assistant", "відповідь для А")
    await db.add_chat_message(42, None, "user", "Б: інше питання")
    await db.add_chat_message(42, None, "assistant", "відповідь для Б")
    before = await _history(cog)

    message = _message()
    interaction = SimpleNamespace(
        user=message.author,
        response=SimpleNamespace(defer=AsyncMock()),
        message=SimpleNamespace(edit=AsyncMock()),
        followup=SimpleNamespace(send=AsyncMock()),
    )
    view = ReplyView(cog, message, answer)
    await view.reroll_button.callback(interaction)

    assert await _history(cog) == before
    cog._send_reply.assert_not_awaited()
    interaction.followup.send.assert_awaited_once_with(REROLL_TOO_LATE, ephemeral=True)

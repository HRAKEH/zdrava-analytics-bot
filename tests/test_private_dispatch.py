"""Exercise real dispatch with fake service and no network."""
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock
import pytest
from aiogram import Bot
from aiogram.types import Chat, Message, User, Update, CallbackQuery
from app.bot import build_dispatcher

@pytest.mark.asyncio
async def test_private_reports_and_backup_commands_only(monkeypatch):
    service = SimpleNamespace(allowed=lambda uid: uid == 101,
                              handle_action=AsyncMock(return_value="synthetic report"),
                              backups=SimpleNamespace(create=Mock(return_value=None)))
    answer = AsyncMock()
    monkeypatch.setattr(Message, "answer", answer)
    dp = build_dispatcher(service)
    async with Bot("123456:synthetic_token") as bot:
        def msg(chat_id, chat_type, uid, text):
            return Message(message_id=1, date=datetime.now(timezone.utc),
                           chat=Chat(id=chat_id, type=chat_type),
                           from_user=User(id=uid, is_bot=False, first_name="Test"),
                           text=text)
        for idx, (chat_id, chat_type, uid, command) in enumerate([
            (-1001, "supergroup", 101, "/today"),
            (-1001, "supergroup", 101, "/backup"),
            (102, "private", 102, "/today"),
        ], 1):
            await dp.feed_update(bot, Update(update_id=idx, message=msg(chat_id,chat_type,uid,command)))
        service.handle_action.assert_not_awaited()
        service.backups.create.assert_not_called()
        answer.assert_not_awaited()
        # Owner callback from a group must not disclose reports either.
        callback = CallbackQuery(id="1", from_user=User(id=101,is_bot=False,first_name="Test"),
                                 chat_instance="synthetic", data="report:today",
                                 message=msg(-1001,"supergroup",101,"menu"))
        await dp.feed_update(bot, Update(update_id=4,callback_query=callback))
        service.handle_action.assert_not_awaited()
        await dp.feed_update(bot, Update(update_id=5,message=msg(101,"private",101,"/today")))
        service.handle_action.assert_awaited_once_with("report:today")
        await dp.feed_update(bot, Update(update_id=6,message=msg(101,"private",101,"/backup")))
        service.backups.create.assert_called_once_with("manual")
        assert answer.await_count == 2

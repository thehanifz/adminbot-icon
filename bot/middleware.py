#bot/middleware.py
# bot/middleware.py
from aiogram import BaseMiddleware
from aiogram.types import Message
from typing import Callable, Dict, Any, Awaitable

class AdminGroupOnlyMiddleware(BaseMiddleware):
    def __init__(self, allowed_chat_ids: list[int]):
        self.allowed_chat_ids = allowed_chat_ids

    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        message: Message,
        data: Dict[str, Any]
    ) -> Any:
        if message.chat.id not in self.allowed_chat_ids:
            await message.answer("❌ Bot ini hanya dapat digunakan di grup resmi.")
            return  # blokir pesan
        return await handler(message, data)

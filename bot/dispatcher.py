import logging
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from bot.config import BOT_TOKEN, ALLOWED_GROUP_IDS
from bot.router_loader import load_routers
from bot.middleware import AdminGroupOnlyMiddleware

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()
dp.include_router(load_routers())
dp.message.middleware(AdminGroupOnlyMiddleware(ALLOWED_GROUP_IDS))

async def start_bot():
    logger.info("🤖 Bot mulai polling")
    await dp.start_polling(bot)

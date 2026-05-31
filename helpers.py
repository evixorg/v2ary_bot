"""
helpers.py  –  توابع کمکی مشترک
"""
import logging
from telegram import Update, InlineKeyboardButton as Btn, InlineKeyboardMarkup as Markup
from telegram.ext import ContextTypes
from telegram.constants import ParseMode

import database as db
import keyboards as kb
from config import OWNER_ID

logger = logging.getLogger(__name__)


def is_admin(user_id: int) -> bool:
    return user_id == OWNER_ID or user_id in db.get_admin_ids()


def is_owner(user_id: int) -> bool:
    return user_id == OWNER_ID


async def check_force_join(update: Update, context: ContextTypes.DEFAULT_TYPE) -> bool:
    channels = db.get_force_channels()
    if not channels:
        return True
    not_joined = []
    for ch in channels:
        try:
            m = await context.bot.get_chat_member(ch["channel_id"], update.effective_user.id)
            if m.status in ("left", "kicked"):
                not_joined.append(ch)
        except Exception as e:
            logger.warning(f"check_force_join error for channel {ch['channel_id']}: {e}")
            not_joined.append(ch)
    if not_joined:
        try:
            await update.effective_message.reply_text(
                "⚠️ *برای استفاده از ربات، ابتدا باید عضو کانال‌های زیر شوید:*",
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=kb.check_join_kb(not_joined),
            )
        except Exception as e:
            logger.error(f"check_force_join reply error: {e}")
        return False
    return True


async def bot_off_alert(update: Update):
    msg = "🔴 *ربات در حال حاضر خاموش است.*\n\nلطفاً بعداً مراجعه کنید."
    try:
        if update.callback_query:
            await update.callback_query.answer("🔴 ربات خاموش است.", show_alert=True)
        elif update.message:
            await update.message.reply_text(msg, parse_mode=ParseMode.MARKDOWN)
    except Exception as e:
        logger.error(f"bot_off_alert error: {e}")


def build_custom_keyboard(buttons_json: list) -> Markup | None:
    """
    ساخت کیبورد از لیست دکمه‌های سفارشی.
    فرمت هر دکمه: {"text": "...", "type": "url|callback_data|...", "value": "..."}
    NOTE: style= حذف شد چون python-telegram-bot پشتیبانی نمی‌کند.
    """
    if not buttons_json:
        return None
    rows = []
    for row in buttons_json:
        row_btns = []
        for btn_data in (row if isinstance(row, list) else [row]):
            t    = btn_data.get("type", "url")
            text = btn_data.get("text", "دکمه")
            val  = btn_data.get("value", "")
            try:
                if t == "url":
                    row_btns.append(Btn(text, url=val))
                elif t == "callback_data":
                    row_btns.append(Btn(text, callback_data=val))
                elif t == "web_app":
                    from telegram import WebAppInfo
                    row_btns.append(Btn(text, web_app=WebAppInfo(url=val)))
                elif t == "login_url":
                    from telegram import LoginUrl
                    row_btns.append(Btn(text, login_url=LoginUrl(url=val)))
                elif t == "switch_inline_query":
                    row_btns.append(Btn(text, switch_inline_query=val))
                elif t == "switch_inline_query_current_chat":
                    row_btns.append(Btn(text, switch_inline_query_current_chat=val))
                elif t == "copy_text":
                    from telegram import CopyTextButton
                    row_btns.append(Btn(text, copy_text=CopyTextButton(text=val)))
                elif t == "pay":
                    row_btns.append(Btn(text, pay=True))
                else:
                    row_btns.append(Btn(text, url=val))
            except Exception as e:
                logger.warning(f"build_custom_keyboard btn error: {e}")
                row_btns.append(Btn(text, callback_data="noop"))
        if row_btns:
            rows.append(row_btns)
    return Markup(rows) if rows else None

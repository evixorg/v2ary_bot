"""
handlers/user_handlers.py  –  هندلرهای کاربر (نسخه ۴)
"""
import logging
from telegram import Update
from telegram.ext import ContextTypes
from telegram.constants import ParseMode

import database as db
import keyboards as kb
from config import CARD_NUMBER, CARD_HOLDER, SUPPORT_USERNAME, CHANNEL_URL
from helpers import check_force_join, is_admin

logger = logging.getLogger(__name__)


# ─── guard ────────────────────────────────────────────────────────────────────

async def _user_guard(update: Update, context: ContextTypes.DEFAULT_TYPE, is_callback=True) -> bool:
    user_id = update.effective_user.id
    query   = update.callback_query if is_callback else None

    if is_admin(user_id):
        return True

    if not db.is_bot_active():
        if query:
            await query.answer("🔴 ربات در حال حاضر خاموش است.", show_alert=True)
        else:
            await update.message.reply_text("🔴 *ربات در حال حاضر خاموش است.*", parse_mode=ParseMode.MARKDOWN)
        return False

    if db.is_banned(user_id):
        if query:
            await query.answer("🚫 حساب شما مسدود شده است.", show_alert=True)
        else:
            await update.message.reply_text("🚫 حساب شما مسدود شده است.")
        return False

    return True


# ─── /start ───────────────────────────────────────────────────────────────────

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    db.upsert_user(user.id, user.username, user.full_name)

    if not await _user_guard(update, context, is_callback=False):
        return

    if not await check_force_join(update, context):
        return

    if not db.has_accepted_terms(user.id):
        terms = db.get_setting("terms_text")
        await update.message.reply_text(
            terms + "\n\n_برای استفاده از ربات باید قوانین را بپذیرید._",
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=kb.terms_kb(),
        )
        return

    channel_url = db.get_setting("channel_url") or CHANNEL_URL
    welcome = db.get_setting("welcome_msg")
    await update.message.reply_text(
        welcome,
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb.main_menu_kb(channel_url),
    )


# ─── main_menu ────────────────────────────────────────────────────────────────

async def main_menu_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    db.upsert_user(query.from_user.id, query.from_user.username, query.from_user.full_name)

    if not await _user_guard(update, context, is_callback=True):
        return

    if not await check_force_join(update, context):
        return

    channel_url = db.get_setting("channel_url") or CHANNEL_URL
    welcome = db.get_setting("welcome_msg")
    try:
        await query.edit_message_text(
            welcome,
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=kb.main_menu_kb(channel_url),
        )
    except Exception:
        await query.message.reply_text(
            welcome,
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=kb.main_menu_kb(channel_url),
        )


# ─── قوانین ───────────────────────────────────────────────────────────────────

async def terms_page_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if not await _user_guard(update, context):
        return
    terms = db.get_setting("terms_text")
    await query.edit_message_text(terms, parse_mode=ParseMode.MARKDOWN, reply_markup=kb.terms_kb())


async def accept_terms_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    db.accept_terms(query.from_user.id)
    channel_url = db.get_setting("channel_url") or CHANNEL_URL
    welcome = db.get_setting("welcome_msg")
    await query.edit_message_text(
        "✅ *قوانین پذیرفته شد.*\n\n" + welcome,
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb.main_menu_kb(channel_url),
    )


# ─── راهنما ───────────────────────────────────────────────────────────────────

async def help_page_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if not await _user_guard(update, context):
        return
    help_text = db.get_setting("help_text")
    await query.edit_message_text(help_text, parse_mode=ParseMode.MARKDOWN, reply_markup=kb.back_main_kb())


# ─── حساب کاربری ─────────────────────────────────────────────────────────────

async def my_account_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if not await _user_guard(update, context):
        return
    u      = db.get_user(query.from_user.id)
    orders = db.get_user_orders(query.from_user.id)
    text = (
        f"👤 *حساب کاربری*\n\n"
        f"نام: {u['full_name']}\n"
        f"آیدی: `{u['user_id']}`\n"
        f"تعداد خرید: {len(orders)}"
    )
    await query.edit_message_text(text, parse_mode=ParseMode.MARKDOWN, reply_markup=kb.account_kb())


async def my_configs_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    orders = db.get_user_orders(query.from_user.id)
    if not orders:
        await query.edit_message_text(
            "📭 *کانفیگ فعالی ندارید.*",
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=kb.account_kb(),
        )
        return

    text = "📋 *کانفیگ‌های فعال شما:*\n\n"
    for o in orders:
        text += (
            f"━━━━━━━━━━━━━━━━\n"
            f"📦 {o['service_name']} | 📊 {o['traffic']}\n"
            f"⏰ انقضا: `{o['expires_at'] or 'نامحدود'}`\n"
            f"🔗 کانفیگ:\n`{o['config_text'] or 'در انتظار تأیید'}`\n\n"
        )
    await query.edit_message_text(text, parse_mode=ParseMode.MARKDOWN, reply_markup=kb.account_kb())


# ─── خرید سرویس ──────────────────────────────────────────────────────────────

async def services_list_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if not await _user_guard(update, context):
        return

    services = db.get_services(active_only=True)
    if not services:
        await query.edit_message_text("❌ در حال حاضر سرویسی موجود نیست.", reply_markup=kb.back_main_kb())
        return

    stocks = {svc["id"]: db.get_service_stock(svc["id"]) for svc in services}
    await query.edit_message_text(
        "📦 *سرویس‌های موجود*\n\nیک سرویس انتخاب کنید:",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb.services_kb(services, stocks),
    )


async def buy_service_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if not await _user_guard(update, context):
        return

    service_id = int(query.data.split("_")[1])
    svc = db.get_service(service_id)
    if not svc:
        await query.answer("❌ سرویس یافت نشد.", show_alert=True)
        return

    stock = db.get_service_stock(service_id)
    if stock == 0:
        await query.answer("❌ این سرویس موجودی ندارد.", show_alert=True)
        return

    order_id = db.create_order(query.from_user.id, service_id)
    context.user_data["pending_order_id"]   = order_id
    context.user_data["pending_service_id"] = service_id

    text = (
        f"🛒 *جزئیات سفارش*\n\n"
        f"📦 سرویس: `{svc['name']}`\n"
        f"⏱ مدت: `{svc['duration']} روز`\n"
        f"📊 ترافیک: `{svc['traffic']}`\n"
        f"💰 مبلغ: `{svc['price']:,} تومان`\n\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"💳 *شماره کارت:*\n`{CARD_NUMBER}`\n"
        f"👤 *صاحب حساب:* {CARD_HOLDER}\n"
        f"━━━━━━━━━━━━━━━━━━━━\n\n"
        f"پس از واریز، روی *«ارسال رسید»* کلیک کنید."
    )
    await query.edit_message_text(text, parse_mode=ParseMode.MARKDOWN, reply_markup=kb.buy_confirm_kb(order_id))


async def out_of_stock_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.answer("❌ این سرویس موجودی ندارد.", show_alert=True)


# ─── پشتیبانی ────────────────────────────────────────────────────────────────

async def support_menu_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if not await _user_guard(update, context):
        return
    await query.edit_message_text(
        "📞 *پشتیبانی*\n\nاز یکی از روش‌های زیر استفاده کنید:",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb.support_menu_kb(SUPPORT_USERNAME),
    )


async def open_ticket_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id

    ticket = db.get_open_ticket(user_id)
    if ticket:
        tid = ticket["id"]
    else:
        tid = db.get_or_create_ticket(user_id)

    context.user_data["support_mode"] = True
    context.user_data["ticket_id"]    = tid

    await query.edit_message_text(
        f"🎫 *تیکت #{tid}*\n\nپیام خود را ارسال کنید. ادمین در اسرع وقت پاسخ می‌دهد.",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb.cancel_ticket_kb(),
    )


async def close_ticket_user_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    ticket = db.get_open_ticket(query.from_user.id)
    if ticket:
        db.close_ticket(ticket["id"])
    context.user_data.pop("support_mode", None)
    context.user_data.pop("ticket_id",    None)
    await query.edit_message_text("✅ تیکت بسته شد.", reply_markup=kb.back_main_kb())


# ─── Text Router ─────────────────────────────────────────────────────────────

async def text_router(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    state   = context.user_data.get("state", "")

    if is_admin(user_id) and state:
        from handlers.admin_handlers import admin_text_router
        await admin_text_router(update, context)
        return

    if context.user_data.get("support_mode"):
        await _handle_user_ticket_message(update, context)
        return


async def _handle_user_ticket_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    ticket_id = context.user_data.get("ticket_id")
    if not ticket_id:
        return

    user = update.effective_user
    text = update.message.text or "[پیام غیر متنی]"

    db.save_support_message(ticket_id, user.id, False, text, update.message.message_id)
    await update.message.reply_text("✅ پیام ارسال شد. منتظر پاسخ باشید.")

    from keyboards import ticket_admin_kb
    notify = (
        f"💬 *تیکت #{ticket_id} – پیام جدید*\n\n"
        f"👤 [{user.full_name}](tg://user?id={user.id}) (`{user.id}`)\n\n"
        f"📝 {text}"
    )
    admin_ids = list(set([OWNER_ID] + db.get_admin_ids()))
    for aid in admin_ids:
        try:
            await context.bot.send_message(
                aid, notify,
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=ticket_admin_kb(ticket_id, user.id),
            )
        except Exception as e:
            logger.warning(f"ارسال نوتیف تیکت به ادمین {aid} ناموفق: {e}")


# import OWNER_ID برای _handle_user_ticket_message
from config import OWNER_ID

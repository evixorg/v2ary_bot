"""
handlers/payment_handlers.py  –  پرداخت و رسید (نسخه ۴)

تغییرات:
- رسید فقط در گروه مدیریت ارسال می‌شود (نه DM ادمین‌ها)
- هنگام تأیید/رد، پیام گروه ویرایش می‌شود و اطلاعات کاربر حفظ می‌ماند
- message_id پیام گروه در DB ذخیره می‌شود
"""
import logging
from telegram import Update
from telegram.ext import ContextTypes
from telegram.constants import ParseMode

import database as db
import keyboards as kb
from config import RECEIPT_GROUP_ID
from helpers import is_admin

logger = logging.getLogger(__name__)


async def submit_receipt_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    order_id = int(query.data.split("_")[2])
    context.user_data["pending_order_id"] = order_id
    context.user_data["state"] = "waiting_receipt"

    await query.edit_message_text(
        "📸 *لطفاً تصویر رسید پرداخت را ارسال کنید:*",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb.back_main_kb(),
    )


async def cancel_payment_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    context.user_data.clear()
    channel_url = db.get_setting("channel_url") or "https://t.me/"
    await query.edit_message_text("❌ سفارش لغو شد.", reply_markup=kb.main_menu_kb(channel_url))


async def receipt_photo_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """دریافت عکس رسید – فقط در حالت waiting_receipt."""
    state = context.user_data.get("state")
    if state != "waiting_receipt":
        if is_admin(update.effective_user.id) and state and state.startswith(("bc_waiting_", "waiting_forward")):
            from handlers.admin_handlers import admin_text_router
            await admin_text_router(update, context)
        return

    order_id = context.user_data.get("pending_order_id")
    if not order_id:
        await update.message.reply_text("❌ خطا. دوباره از /start شروع کنید.")
        return

    order = db.get_order(order_id)
    if not order:
        await update.message.reply_text("❌ سفارش یافت نشد.")
        return

    photo   = update.message.photo[-1]
    file_id = photo.file_id
    db.set_order_receipt(order_id, file_id, "photo")
    context.user_data.clear()

    await update.message.reply_text(
        "✅ *رسید دریافت شد.*\n\nبعد از تأیید ادمین، کانفیگ ارسال می‌شود.",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb.back_main_kb(),
    )

    await _notify_receipt_to_group(update, context, order, file_id, order_id)


async def _notify_receipt_to_group(update, context, order, file_id, order_id):
    """ارسال رسید فقط به گروه مدیریت."""
    # تبدیل sqlite3.Row به dict برای دسترسی آسان
    if hasattr(order, 'keys'):
        order_dict = dict(order)
    else:
        order_dict = order

    user = update.effective_user
    caption = (
        f"🧾 *رسید جدید – سفارش \\#{order_id}*\n\n"
        f"👤 [{_escape(user.full_name)}](tg://user?id={user.id})\n"
        f"🆔 `{user.id}`\n"
        f"📦 {_escape(order_dict['service_name'])}\n"
        f"💰 {order_dict['price']:,} تومان"
    )
    markup = kb.pending_order_kb(order_id)

    if not RECEIPT_GROUP_ID or RECEIPT_GROUP_ID == -100123456789:
        logger.warning("RECEIPT_GROUP_ID تنظیم نشده است. رسید ارسال نشد.")
        return

    try:
        sent = await context.bot.send_photo(
            chat_id=RECEIPT_GROUP_ID,
            photo=file_id,
            caption=caption,
            parse_mode=ParseMode.MARKDOWN_V2,
            reply_markup=markup,
        )
        db.set_order_group_msg(order_id, sent.message_id)
    except Exception as e:
        logger.error(f"ارسال رسید به گروه ناموفق بود: {e}")
        # fallback بدون markdown
        try:
            caption_plain = (
                f"🧾 رسید جدید – سفارش #{order_id}\n\n"
                f"👤 {user.full_name}\n"
                f"🆔 {user.id}\n"
                f"📦 {order_dict['service_name']}\n"
                f"💰 {order_dict['price']:,} تومان"
            )
            sent = await context.bot.send_photo(
                chat_id=RECEIPT_GROUP_ID,
                photo=file_id,
                caption=caption_plain,
                reply_markup=markup,
            )
            db.set_order_group_msg(order_id, sent.message_id)
        except Exception as e2:
            logger.error(f"ارسال رسید به گروه (fallback) هم ناموفق بود: {e2}")


def _escape(text: str) -> str:
    """Escape کاراکترهای خاص MarkdownV2."""
    if not text:
        return ""
    for ch in r'_*[]()~`>#+-=|{}.!\\':
        text = text.replace(ch, f"\\{ch}")
    return text


# ─── Approve / Reject ─────────────────────────────────────────────────────────

async def approve_payment_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query

    if not is_admin(query.from_user.id):
        await query.answer("⛔ شما ادمین نیستید!", show_alert=True)
        return

    await query.answer("⏳ در حال پردازش...")
    order_id = int(query.data.split("_")[1])
    order    = db.get_order(order_id)
    if not order:
        await query.answer("❌ سفارش یافت نشد.", show_alert=True)
        return

    # تبدیل sqlite3.Row به dict برای دسترسی آسان
    order_dict = dict(order) if hasattr(order, 'keys') else order

    if order_dict["status"] == "approved":
        await query.answer("⚠️ این سفارش قبلاً تأیید شده است.", show_alert=True)
        return

    cfg = db.get_available_config(order_dict["service_id"])
    if not cfg:
        await query.answer("❌ موجودی کانفیگ تمام شد!", show_alert=True)
        return

    cfg_dict = dict(cfg) if hasattr(cfg, 'keys') else cfg

    db.approve_order(order_id, cfg_dict["id"], order_dict["duration"])
    db.mark_config_sold(cfg_dict["id"], order_id)

    # ── ویرایش پیام گروه با حفظ اطلاعات کاربر ──
    user_info = _get_user_info_text(order_dict)
    new_caption = (
        f"✅ *سفارش \\#{order_id} تأیید شد*\n\n"
        f"{user_info}"
        f"👮 توسط: {_escape(query.from_user.full_name)}"
    )
    edit_success = await _edit_group_message(context, order_dict, new_caption)

    # ارسال کانفیگ به کاربر
    user_notified = False
    try:
        await context.bot.send_message(
            chat_id=order_dict["user_id"],
            text=(
                f"🎉 *سفارش شما تأیید شد\\!*\n\n"
                f"📦 سرویس: `{_escape(order_dict['service_name'])}`\n"
                f"📊 ترافیک: `{_escape(order_dict.get('traffic') or '-')}`\n"
                f"⏰ انقضا: `{order_dict['duration']} روز`\n\n"
                f"🔗 *کانفیگ شما:*\n`{_escape(cfg_dict['config'])}`\n\n"
                f"ممنون از خریدتون 🙏"
            ),
            parse_mode=ParseMode.MARKDOWN_V2,
            reply_markup=kb.back_main_kb(),
        )
        user_notified = True
    except Exception as e:
        logger.error(f"ارسال کانفیگ به کاربر {order_dict['user_id']} ناموفق: {e}")
        # fallback بدون markdown
        try:
            await context.bot.send_message(
                chat_id=order_dict["user_id"],
                text=(
                    f"✅ سفارش شما تأیید شد!\n\n"
                    f"سرویس: {order_dict['service_name']}\n"
                    f"کانفیگ شما:\n{cfg_dict['config']}"
                ),
                reply_markup=kb.back_main_kb(),
            )
            user_notified = True
        except Exception as e2:
            logger.error(f"ارسال کانفیگ fallback هم ناموفق: {e2}")

    # اطلاع‌رسانی به ادمین
    status_msg = "✅ سفارش تأیید شد"
    if edit_success:
        status_msg += " و پیام گروه ویرایش شد"
    if user_notified:
        status_msg += " و کاربر مطلع شد"
    else:
        status_msg += " ⚠️ اما ارسال به کاربر ناموفق بود"

    await query.answer(status_msg, show_alert=True)


async def reject_payment_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query

    if not is_admin(query.from_user.id):
        await query.answer("⛔ شما ادمین نیستید!", show_alert=True)
        return

    await query.answer("⏳ در حال پردازش...")
    order_id = int(query.data.split("_")[1])
    order    = db.get_order(order_id)
    if not order:
        await query.answer("❌ سفارش یافت نشد.", show_alert=True)
        return

    # تبدیل sqlite3.Row به dict برای دسترسی آسان
    order_dict = dict(order) if hasattr(order, 'keys') else order

    if order_dict["status"] == "rejected":
        await query.answer("⚠️ این سفارش قبلاً رد شده است.", show_alert=True)
        return

    db.reject_order(order_id)

    user_info = _get_user_info_text(order_dict)
    new_caption = (
        f"❌ *سفارش \\#{order_id} رد شد*\n\n"
        f"{user_info}"
        f"👮 توسط: {_escape(query.from_user.full_name)}"
    )
    edit_success = await _edit_group_message(context, order_dict, new_caption)

    user_notified = False
    try:
        await context.bot.send_message(
            chat_id=order_dict["user_id"],
            text="❌ *رسید پرداخت شما تأیید نشد\\.* \n\nلطفاً با پشتیبانی تماس بگیرید\\.",
            parse_mode=ParseMode.MARKDOWN_V2,
            reply_markup=kb.back_main_kb(),
        )
        user_notified = True
    except Exception as e:
        logger.error(f"اطلاع‌رسانی رد سفارش به کاربر {order_dict['user_id']} ناموفق: {e}")
        try:
            await context.bot.send_message(
                chat_id=order_dict["user_id"],
                text="❌ رسید پرداخت شما تأیید نشد.\n\nلطفاً با پشتیبانی تماس بگیرید.",
                reply_markup=kb.back_main_kb(),
            )
            user_notified = True
        except Exception:
            pass

    # اطلاع‌رسانی به ادمین
    status_msg = "❌ سفارش رد شد"
    if edit_success:
        status_msg += " و پیام گروه ویرایش شد"
    if user_notified:
        status_msg += " و کاربر مطلع شد"
    else:
        status_msg += " ⚠️ اما ارسال به کاربر ناموفق بود"

    await query.answer(status_msg, show_alert=True)


def _get_user_info_text(order) -> str:
    """اطلاعات کاربر برای نمایش در پیام ویرایش‌شده گروه."""
    # تبدیل sqlite3.Row به dict برای دسترسی آسان
    if hasattr(order, 'keys'):
        order_dict = dict(order)
    else:
        order_dict = order

    username = order_dict.get("username") or ""
    full_name = order_dict.get("full_name") or "نامشخص"
    service = order_dict.get("service_name") or "-"
    price = order_dict.get("price", 0)
    uid = order_dict.get("user_id", 0)
    return (
        f"👤 [{_escape(full_name)}](tg://user?id={uid})\n"
        f"🆔 `{uid}`\n"
        f"📦 {_escape(service)}\n"
        f"💰 {price:,} تومان\n\n"
    )


async def _edit_group_message(context, order, new_caption: str) -> bool:
    """ویرایش پیام رسید در گروه با حفظ اطلاعات کاربر. برمی‌گرداند True اگر موفق باشد."""
    # تبدیل sqlite3.Row به dict برای دسترسی آسان
    if hasattr(order, 'keys'):
        order_dict = dict(order)
    else:
        order_dict = order

    group_msg_id = order_dict.get("group_msg_id")
    if not group_msg_id or not RECEIPT_GROUP_ID or RECEIPT_GROUP_ID == -100123456789:
        logger.warning("group_msg_id یا RECEIPT_GROUP_ID تنظیم نشده است")
        return False
    try:
        await context.bot.edit_message_caption(
            chat_id=RECEIPT_GROUP_ID,
            message_id=group_msg_id,
            caption=new_caption,
            parse_mode=ParseMode.MARKDOWN_V2,
        )
        logger.info(f"پیام گروه {group_msg_id} با موفقیت ویرایش شد")
        return True
    except Exception as e:
        logger.warning(f"ویرایش پیام گروه ناموفق (MarkdownV2): {e}")
        try:
            plain = new_caption.replace("\\", "").replace("*", "").replace("`", "")
            await context.bot.edit_message_caption(
                chat_id=RECEIPT_GROUP_ID,
                message_id=group_msg_id,
                caption=plain,
            )
            logger.info(f"پیام گروه {group_msg_id} با plain text ویرایش شد")
            return True
        except Exception as e2:
            logger.error(f"ویرایش پیام گروه (plain) هم ناموفق: {e2}")
            return False

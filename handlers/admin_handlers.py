"""
handlers/admin_handlers.py  –  پنل ادمین (نسخه ۴)

تغییرات:
- حذف style= از Btn
- ارسال همگانی هوشمند: نوع محتوا خودکار تشخیص داده می‌شود
- پشتیبانی از فرمت‌بندی (bold/italic/spoiler/...) در broadcast و تنظیمات
- رسیدهای در انتظار: لینک به پیام گروه + صفحه‌بندی
"""
import asyncio
import logging
from telegram import Update, InlineKeyboardButton as Btn, InlineKeyboardMarkup as Markup
from telegram.ext import ContextTypes
from telegram.constants import ParseMode

import database as db
import keyboards as kb
from config import OWNER_ID, RECEIPT_GROUP_ID
from helpers import is_admin, is_owner, build_custom_keyboard

logger = logging.getLogger(__name__)
PAGE_SIZE = 10


# ─── helpers ──────────────────────────────────────────────────────────────────

def _admin_guard(fn):
    async def wrapper(update: Update, context: ContextTypes.DEFAULT_TYPE):
        q = update.callback_query
        await q.answer()
        if not is_admin(q.from_user.id):
            await q.answer("⛔ دسترسی ندارید.", show_alert=True)
            return
        return await fn(update, context)
    wrapper.__name__ = fn.__name__
    return wrapper


def _back_to_manage_kb(service_id: int) -> Markup:
    return Markup([[Btn("🔙 بازگشت", callback_data=f"manage_svc_{service_id}")]])


def _paginated_kb(page: int, total: int, prefix: str) -> Markup:
    max_page = max(0, (total - 1) // PAGE_SIZE)
    nav = []
    if page > 0:
        nav.append(Btn("◀️ قبلی", callback_data=f"{prefix}_{page-1}"))
    if page < max_page:
        nav.append(Btn("▶️ بعدی", callback_data=f"{prefix}_{page+1}"))
    rows = []
    if nav:
        rows.append(nav)
    rows.append([Btn("🔙 بازگشت به پنل ادمین", callback_data="admin_panel")])
    return Markup(rows)


# ─── Entry ────────────────────────────────────────────────────────────────────

async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("⛔ دسترسی ندارید.")
        return
    context.user_data.clear()
    await update.message.reply_text(
        "🛠 *پنل مدیریت*",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb.admin_main_kb(),
    )


@_admin_guard
async def admin_panel_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    await update.callback_query.edit_message_text(
        "🛠 *پنل مدیریت*",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb.admin_main_kb(),
    )


# ─── آمار و گزارشات ───────────────────────────────────────────────────────────

@_admin_guard
async def statistics_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """نمایش آمار کامل ربات با اطلاعات مالی."""
    stats = db.get_statistics()

    if not stats:
        await update.callback_query.answer("❌ خطا در دریافت آمار", show_alert=True)
        return

    # ساخت متن آمار
    text = "📊 *آمار و گزارشات ربات*\n\n"

    # آمار کاربران
    text += "👥 *کاربران:*\n"
    text += f"├ کل کاربران: `{stats['users']['total']:,}`\n"
    text += f"├ کاربران فعال: `{stats['users']['active']:,}`\n"
    text += f"└ کاربران بن شده: `{stats['users']['banned']:,}`\n\n"

    # آمار سرویس‌ها
    text += "📦 *سرویس‌ها و کانفیگ‌ها:*\n"
    text += f"├ تعداد سرویس‌ها: `{stats['services']['total']:,}`\n"
    text += f"├ کل کانفیگ‌ها: `{stats['services']['configs_total']:,}`\n"
    text += f"├ کانفیگ‌های فروخته شده: `{stats['services']['configs_sold']:,}`\n"
    text += f"└ کانفیگ‌های موجود: `{stats['services']['configs_available']:,}`\n\n"

    # آمار سفارشات
    text += "🛒 *سفارشات:*\n"
    text += f"├ کل سفارشات: `{stats['orders']['total']:,}`\n"
    text += f"├ در انتظار تایید: `{stats['orders']['pending']:,}`\n"
    text += f"├ تایید شده: `{stats['orders']['approved']:,}`\n"
    text += f"└ رد شده: `{stats['orders']['rejected']:,}`\n\n"

    # آمار مالی
    text += "💰 *گزارش مالی:*\n"
    text += f"├ کل درآمد: `{stats['financial']['total_revenue']:,}` تومان\n"
    text += f"└ درآمد در انتظار: `{stats['financial']['pending_revenue']:,}` تومان\n\n"

    # آمار اشتراک‌ها
    text += "📋 *اشتراک‌ها:*\n"
    text += f"└ اشتراک‌های فعال: `{stats['subscriptions']['active']:,}`\n\n"

    # آمار تیکت‌ها
    text += "🎫 *پشتیبانی:*\n"
    text += f"├ کل تیکت‌ها: `{stats['tickets']['total']:,}`\n"
    text += f"├ تیکت‌های باز: `{stats['tickets']['open']:,}`\n"
    text += f"└ تیکت‌های بسته: `{stats['tickets']['closed']:,}`\n\n"

    # محبوب‌ترین سرویس‌ها
    if stats['popular_services']:
        text += "🏆 *محبوب‌ترین سرویس‌ها:*\n"
        for i, svc in enumerate(stats['popular_services'], 1):
            text += f"{i}. {svc['name']}: `{svc['sales']:,}` فروش\n"

    await update.callback_query.edit_message_text(
        text,
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb.admin_back_kb(),
    )


# ─── خاموش/روشن ──────────────────────────────────────────────────────────────

@_admin_guard
async def toggle_bot_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    current = db.is_bot_active()
    db.set_setting("bot_active", "0" if current else "1")
    status = "روشن ✅" if not current else "خاموش 🔴"
    await update.callback_query.answer(f"ربات {status} شد.", show_alert=True)
    await update.callback_query.edit_message_text(
        f"🤖 ربات الان *{status}* است.",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb.admin_main_kb(),
    )


# ─── مدیریت سرویس‌ها ──────────────────────────────────────────────────────────

@_admin_guard
async def admin_services_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    services = db.get_services(active_only=True)
    stocks = {svc["id"]: db.get_service_stock(svc["id"]) for svc in services}
    await update.callback_query.edit_message_text(
        "📦 *مدیریت سرویس‌ها*",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb.admin_services_kb(services, stocks),
    )


@_admin_guard
async def add_service_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["state"] = "waiting_add_service"
    context.user_data["add_service_step"] = 0
    context.user_data["new_service"] = {}
    await update.callback_query.edit_message_text(
        "➕ *افزودن سرویس جدید*\n\nنام سرویس را وارد کنید:",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb.admin_back_kb(),
    )


@_admin_guard
async def manage_service_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    service_id = int(update.callback_query.data.split("_")[2])
    svc = db.get_service(service_id)
    if not svc:
        await update.callback_query.answer("❌ سرویس یافت نشد.", show_alert=True)
        return
    stock = db.get_service_stock(service_id)
    await update.callback_query.edit_message_text(
        f"📦 *{svc['name']}*\n\n"
        f"💰 قیمت: {svc['price']:,} تومان\n"
        f"⏱ مدت: {svc['duration']} روز\n"
        f"📊 ترافیک: {svc['traffic']}\n"
        f"📦 موجودی: {stock} کانفیگ",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb.manage_service_kb(service_id),
    )


@_admin_guard
async def add_config_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    service_id = int(update.callback_query.data.split("_")[2])
    context.user_data["state"] = "waiting_add_config"
    context.user_data["config_service_id"] = service_id
    await update.callback_query.edit_message_text(
        "🔗 *افزودن کانفیگ*\n\nکانفیگ V2Ray را ارسال کنید:\n_(چندین کانفیگ را با خط جدید جدا کنید)_",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=_back_to_manage_kb(service_id),
    )


@_admin_guard
async def list_configs_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    service_id = int(update.callback_query.data.split("_")[2])
    configs = db.get_configs_by_service(service_id)
    text = f"📋 *کانفیگ‌های سرویس #{service_id}*\n\n"
    for c in configs:
        status = "✅ فروخته" if c["is_sold"] else "🟢 موجود"
        cfg_preview = c["config"][:35] + "..." if len(c["config"]) > 35 else c["config"]
        text += f"{status} – `{cfg_preview}`\n"
    if not configs:
        text += "_هیچ کانفیگی ثبت نشده_"
    await update.callback_query.edit_message_text(
        text, parse_mode=ParseMode.MARKDOWN, reply_markup=_back_to_manage_kb(service_id),
    )


@_admin_guard
async def delete_service_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    service_id = int(update.callback_query.data.split("_")[2])
    db.delete_service(service_id)
    await update.callback_query.answer("✅ سرویس غیرفعال شد.", show_alert=True)
    services = db.get_services(active_only=True)
    stocks = {svc["id"]: db.get_service_stock(svc["id"]) for svc in services}
    await update.callback_query.edit_message_text(
        "📦 *مدیریت سرویس‌ها*",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb.admin_services_kb(services, stocks),
    )


# ─── رسیدهای در انتظار (با صفحه‌بندی و لینک به گروه) ────────────────────────

@_admin_guard
async def pending_payments_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    # parse page number from pattern pending_page_N or default 0
    data = query.data
    if data.startswith("pending_page_"):
        page = int(data.split("_")[2])
    else:
        page = 0
    await _show_pending_page(query, page)


async def _show_pending_page(query, page: int):
    total = db.count_pending_orders()
    if total == 0:
        await query.edit_message_text(
            "✅ هیچ رسیدی در انتظار نیست.",
            reply_markup=kb.admin_back_kb(),
        )
        return

    orders = db.get_pending_orders(page=page, page_size=PAGE_SIZE)
    max_page = max(0, (total - 1) // PAGE_SIZE)
    text = f"🧾 *رسیدهای در انتظار* – {total} رسید (صفحه {page+1}/{max_page+1})\n\n"
    text += "روی هر ردیف کلیک کنید تا به پیام رسید در گروه بروید:\n"

    await query.edit_message_text(
        text,
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb.pending_payments_kb(
            [dict(o) for o in orders], page, total, RECEIPT_GROUP_ID
        ),
    )


# ─── ارسال همگانی هوشمند ──────────────────────────────────────────────────────
# ادمین هر نوع محتوایی بفرسته، خودکار تشخیص داده و ارسال می‌شود

@_admin_guard
async def broadcast_menu_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    for k in ("bc_data", "bc_buttons", "bc_pin", "bc_type"):
        context.user_data.pop(k, None)
    context.user_data.pop("state", None)
    await update.callback_query.edit_message_text(
        "📢 *ارسال همگانی*\n\n"
        "پیام، عکس، ویدیو، گیف یا استیکر مورد نظر را ارسال کنید.\n"
        "_(ربات نوع محتوا را خودکار تشخیص می‌دهد)_\n\n"
        "✅ فرمت‌بندی متن (بولد، ایتالیک، اسپویلر و...) حفظ می‌شود.",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=Markup([
            [Btn("🚀 شروع ارسال همگانی", callback_data="bc_auto")],
            [Btn("🔙 بازگشت", callback_data="admin_panel")],
        ]),
    )


@_admin_guard
async def broadcast_type_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """bc_auto: شروع انتظار برای دریافت محتوا."""
    context.user_data["bc_data"] = {}
    context.user_data["bc_buttons"] = []
    context.user_data["bc_pin"] = False
    context.user_data["state"] = "bc_waiting_auto"
    await update.callback_query.edit_message_text(
        "📤 *ارسال همگانی*\n\n"
        "محتوای مورد نظر را ارسال کنید:\n"
        "• متن (با فرمت‌بندی دلخواه)\n"
        "• عکس (با یا بدون کپشن)\n"
        "• ویدیو (با یا بدون کپشن)\n"
        "• گیف / انیمیشن\n"
        "• استیکر",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb.admin_back_kb(),
    )


@_admin_guard
async def bc_toggle_pin_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    current = context.user_data.get("bc_pin", False)
    context.user_data["bc_pin"] = not current
    await update.callback_query.edit_message_reply_markup(
        reply_markup=kb.broadcast_options_kb(not current)
    )


@_admin_guard
async def bc_add_button_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["state"] = "bc_waiting_button"
    await update.callback_query.edit_message_text(
        "🔘 *افزودن دکمه شیشه‌ای*\n\n"
        "هر خط = یک دکمه با فرمت:\n"
        "`متن | نوع | مقدار`\n\n"
        "نوع‌ها: `url` · `callback_data` · `copy_text`\n\n"
        "برای ردیف جدید: `---`\n\n"
        "مثال:\n"
        "`کانال ما | url | https://t.me/ch`\n"
        "`---`\n"
        "`کد تخفیف | copy_text | DISC10`",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb.admin_back_kb(),
    )


@_admin_guard
async def bc_send_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    bc_data    = context.user_data.get("bc_data", {})
    bc_type    = context.user_data.get("bc_type", "")
    bc_buttons = context.user_data.get("bc_buttons", [])
    bc_pin     = context.user_data.get("bc_pin", False)

    if not bc_data or not bc_type:
        await query.answer("❌ ابتدا محتوا را ارسال کنید.", show_alert=True)
        return

    reply_markup = build_custom_keyboard(bc_buttons) if bc_buttons else None
    user_ids = db.get_all_user_ids()
    context.user_data.clear()

    status_msg = await query.edit_message_text(
        f"📤 در حال ارسال به {len(user_ids)} کاربر..."
    )

    sent = failed = pinned = 0
    for uid in user_ids:
        try:
            sent_msg = await _send_broadcast(context, uid, bc_type, bc_data, reply_markup)
            sent += 1
            if bc_pin and sent_msg:
                try:
                    await context.bot.pin_chat_message(uid, sent_msg.message_id, disable_notification=True)
                    pinned += 1
                except Exception:
                    pass
        except Exception:
            failed += 1
        await asyncio.sleep(0.05)

    pin_text = f"\n📌 پین شد: {pinned}" if bc_pin else ""
    try:
        await status_msg.edit_text(
            f"✅ *ارسال همگانی تمام شد*\n\n✔️ موفق: {sent}\n❌ خطا: {failed}{pin_text}",
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=kb.admin_back_kb(),
        )
    except Exception:
        pass


async def _send_broadcast(context, chat_id, bc_type, bc_data, reply_markup):
    """ارسال یک پیام broadcast با حفظ فرمت‌بندی."""
    file_id     = bc_data.get("file_id")
    caption     = bc_data.get("caption") or None
    caption_ent = bc_data.get("caption_entities") or None
    text        = bc_data.get("text") or ""
    entities    = bc_data.get("entities") or None

    if bc_type == "text":
        return await context.bot.send_message(
            chat_id, text, entities=entities, reply_markup=reply_markup
        )
    elif bc_type == "photo":
        return await context.bot.send_photo(
            chat_id, file_id,
            caption=caption, caption_entities=caption_ent,
            reply_markup=reply_markup,
        )
    elif bc_type == "video":
        return await context.bot.send_video(
            chat_id, file_id,
            caption=caption, caption_entities=caption_ent,
            reply_markup=reply_markup,
        )
    elif bc_type == "gif":
        return await context.bot.send_animation(
            chat_id, file_id,
            caption=caption, caption_entities=caption_ent,
            reply_markup=reply_markup,
        )
    elif bc_type == "sticker":
        return await context.bot.send_sticker(chat_id, file_id, reply_markup=reply_markup)


# ─── فوروارد همگانی ───────────────────────────────────────────────────────────

@_admin_guard
async def forward_broadcast_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["state"] = "waiting_forward_source"
    context.user_data["fwd_pin"] = False
    await update.callback_query.edit_message_text(
        "↪️ *فوروارد همگانی*\n\nپیامی که می‌خواهید برای همه فوروارد شود را ارسال کنید.",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb.forward_options_kb(False),
    )


@_admin_guard
async def fwd_toggle_pin_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    current = context.user_data.get("fwd_pin", False)
    context.user_data["fwd_pin"] = not current
    await update.callback_query.edit_message_reply_markup(
        reply_markup=kb.forward_options_kb(not current)
    )


# ─── کاربران (با صفحه‌بندی) ───────────────────────────────────────────────────

@_admin_guard
async def users_list_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    page = int(query.data.split("_")[2]) if query.data.startswith("users_list_") else 0
    await _show_users_page(query, page)


async def _show_users_page(query, page: int):
    users = db.get_all_users()
    total = len(users)
    start = page * PAGE_SIZE
    chunk = users[start:start + PAGE_SIZE]
    text = f"👥 *کاربران* ({total} نفر) – صفحه {page+1}/{max(1,(total+PAGE_SIZE-1)//PAGE_SIZE)}\n\n"
    for u in chunk:
        s = "🔴" if u["is_banned"] else "🟢"
        text += f"{s} [{u['full_name']}](tg://user?id={u['user_id']}) – `{u['user_id']}`\n"
    await query.edit_message_text(
        text, parse_mode=ParseMode.MARKDOWN,
        reply_markup=_paginated_kb(page, total, "users_list"),
    )


@_admin_guard
async def search_user_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["state"] = "waiting_search_user"
    await update.callback_query.edit_message_text(
        "🔍 نام، یوزرنیم یا آیدی کاربر را وارد کنید:",
        reply_markup=kb.admin_back_kb(),
    )


@_admin_guard
async def ban_user_action_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = int(update.callback_query.data.split("_")[1])
    db.ban_user(uid)
    await update.callback_query.answer("🚫 کاربر بن شد.", show_alert=True)
    u = db.get_user(uid)
    if u:
        await update.callback_query.edit_message_reply_markup(
            reply_markup=kb.user_action_kb(uid, True)
        )


@_admin_guard
async def unban_user_action_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = int(update.callback_query.data.split("_")[1])
    db.unban_user(uid)
    await update.callback_query.answer("✅ کاربر آنبن شد.", show_alert=True)
    u = db.get_user(uid)
    if u:
        await update.callback_query.edit_message_reply_markup(
            reply_markup=kb.user_action_kb(uid, False)
        )


@_admin_guard
async def active_subs_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    page = int(query.data.split("_")[2]) if query.data.startswith("active_subs_") else 0
    subs = db.get_active_subscriptions()
    total = len(subs)
    start = page * PAGE_SIZE
    chunk = subs[start:start + PAGE_SIZE]
    text = f"📋 *اشتراک‌های فعال* ({total}) – صفحه {page+1}/{max(1,(total+PAGE_SIZE-1)//PAGE_SIZE)}\n\n"
    for s in chunk:
        text += (
            f"👤 {s['full_name']} (`{s['user_id']}`)\n"
            f"📦 {s['service_name']} | ⏰ {s['expires_at'] or 'نامحدود'}\n\n"
        )
    await query.edit_message_text(
        text, parse_mode=ParseMode.MARKDOWN,
        reply_markup=_paginated_kb(page, total, "active_subs"),
    )


# ─── جوین اجباری ──────────────────────────────────────────────────────────────

@_admin_guard
async def forced_join_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    channels = db.get_force_channels()
    await update.callback_query.edit_message_text(
        f"🔒 *جوین اجباری* ({len(channels)} کانال)",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb.force_join_kb(channels),
    )


@_admin_guard
async def add_channel_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["state"] = "waiting_add_channel"
    await update.callback_query.edit_message_text(
        "➕ آیدی کانال، لینک و عنوان را با | جدا کنید:\n`@channel | https://t.me/... | عنوان`",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb.admin_back_kb(),
    )


@_admin_guard
async def del_channel_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    fid = int(update.callback_query.data.split("_")[2])
    db.delete_force_channel(fid)
    await update.callback_query.answer("✅ کانال حذف شد.", show_alert=True)
    channels = db.get_force_channels()
    await update.callback_query.edit_message_text(
        f"🔒 *جوین اجباری* ({len(channels)} کانال)",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb.force_join_kb(channels),
    )


# ─── مدیریت ادمین‌ها ──────────────────────────────────────────────────────────

async def admin_manage_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if not is_owner(query.from_user.id):
        await query.answer("⛔ فقط مالک ربات می‌تواند ادمین مدیریت کند.", show_alert=True)
        return
    admins = db.get_admins()
    await query.edit_message_text(
        f"🛡 *مدیریت ادمین‌ها* ({len(admins)} ادمین)",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb.admin_manage_kb(admins),
    )


async def add_admin_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if not is_owner(query.from_user.id):
        await query.answer("⛔ فقط مالک ربات.", show_alert=True)
        return
    context.user_data["state"] = "waiting_add_admin"
    await query.edit_message_text("🛡 آیدی عددی ادمین جدید را وارد کنید:", reply_markup=kb.admin_back_kb())


async def del_admin_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if not is_owner(query.from_user.id):
        await query.answer("⛔ فقط مالک ربات.", show_alert=True)
        return
    uid = int(query.data.split("_")[2])
    db.remove_admin(uid)
    await query.answer("✅ ادمین حذف شد.", show_alert=True)
    admins = db.get_admins()
    await query.edit_message_text(
        "🛡 *مدیریت ادمین‌ها*",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb.admin_manage_kb(admins),
    )


# ─── تنظیمات ──────────────────────────────────────────────────────────────────

@_admin_guard
async def admin_settings_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.callback_query.edit_message_text(
        "⚙️ *تنظیمات ربات*",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb.admin_settings_kb(),
    )


@_admin_guard
async def edit_text_setting_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    action = update.callback_query.data   # e.g. "edit_welcome"
    key    = action[5:]                   # "welcome" / "terms" / "help" / "channel"
    context.user_data["state"] = f"editing_{key}"
    prompts = {
        "welcome": "✏️ متن خوش‌آمد جدید را ارسال کنید:\n_(فرمت‌بندی تلگرام مثل **بولد**، __ایتالیک__، ||اسپویلر|| حفظ می‌شود)_",
        "terms":   "✏️ متن قوانین جدید را ارسال کنید:",
        "help":    "✏️ متن راهنما جدید را ارسال کنید:",
        "channel": "🔗 لینک کانال جدید را ارسال کنید (مثال: https://t.me/mychannel):",
    }
    await update.callback_query.edit_message_text(
        prompts.get(key, "متن جدید را ارسال کنید:"),
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb.admin_back_kb(),
    )


# ─── پشتیبانی (ادمین) ────────────────────────────────────────────────────────

@_admin_guard
async def reply_ticket_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    parts     = update.callback_query.data.split("_")
    ticket_id = int(parts[2])
    user_id   = int(parts[3])
    context.user_data["state"]           = "waiting_ticket_reply"
    context.user_data["reply_ticket_id"] = ticket_id
    context.user_data["reply_user_id"]   = user_id
    await update.callback_query.edit_message_text(
        f"💬 پیام پاسخ به تیکت #{ticket_id} را ارسال کنید:",
        reply_markup=kb.admin_back_kb(),
    )


@_admin_guard
async def close_ticket_admin_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    ticket_id = int(update.callback_query.data.split("_")[2])
    ticket    = db.get_ticket(ticket_id)

    if not ticket:
        await update.callback_query.answer("❌ تیکت یافت نشد.", show_alert=True)
        return

    if ticket['status'] == 'closed':
        await update.callback_query.answer("⚠️ این تیکت قبلاً بسته شده است.", show_alert=True)
        return

    db.close_ticket(ticket_id)
    await update.callback_query.answer("✅ تیکت بسته شد.", show_alert=True)

    # اطلاع‌رسانی به کاربر
    if ticket:
        try:
            await context.bot.send_message(
                ticket["user_id"],
                "🔒 *تیکت پشتیبانی شما توسط ادمین بسته شد.*",
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=kb.back_main_kb(),
            )
        except Exception as e:
            logger.warning(f"ارسال اطلاع بستن تیکت به کاربر {ticket['user_id']} ناموفق: {e}")

    # بازگشت به لیست تیکت‌ها
    tickets = db.get_open_tickets()
    await update.callback_query.edit_message_text(
        f"🎫 *تیکت‌های باز* ({len(tickets)})\n\n✅ تیکت #{ticket_id} بسته شد.",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb.open_tickets_kb(tickets),
    )


@_admin_guard
async def open_tickets_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tickets = db.get_open_tickets()
    await update.callback_query.edit_message_text(
        f"🎫 *تیکت‌های باز* ({len(tickets)})",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb.open_tickets_kb(tickets),
    )


@_admin_guard
async def view_ticket_cb(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """نمایش جزئیات یک تیکت با امکان پاسخ و بستن."""
    query = update.callback_query
    ticket_id = int(query.data.split("_")[2])

    ticket = db.get_ticket(ticket_id)
    if not ticket:
        await query.answer("❌ تیکت یافت نشد.", show_alert=True)
        return

    # دریافت پیام‌های تیکت
    messages = db.get_ticket_messages(ticket_id)

    # ساخت متن نمایش تیکت
    text = f"🎫 *تیکت #{ticket_id}*\n"
    text += f"👤 کاربر: `{ticket['user_id']}`\n"
    text += f"📅 تاریخ: {ticket['created_at']}\n"
    text += f"📊 وضعیت: {'🟢 باز' if ticket['status'] == 'open' else '🔴 بسته'}\n"
    text += f"💬 تعداد پیام‌ها: {len(messages)}\n\n"
    text += "━━━━━━━━━━━━━━━━\n\n"

    # نمایش آخرین پیام‌ها (حداکثر 5 پیام)
    recent_messages = messages[-5:] if len(messages) > 5 else messages
    for msg in recent_messages:
        sender = "👮 ادمین" if msg['is_admin'] else "👤 کاربر"
        msg_text = msg['text'][:100] + "..." if len(msg['text']) > 100 else msg['text']
        text += f"{sender}: {msg_text}\n\n"

    if len(messages) > 5:
        text += f"_و {len(messages) - 5} پیام دیگر..._\n\n"

    await query.edit_message_text(
        text,
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb.ticket_detail_kb(ticket_id, ticket['user_id'], ticket['status']),
    )


# ─── Text / Media Router (ادمین) ──────────────────────────────────────────────

async def admin_text_router(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """پردازش همه پیام‌های متنی و مدیای ادمین."""
    if not is_admin(update.effective_user.id):
        return

    state = context.user_data.get("state", "")
    msg   = update.message

    if state == "waiting_forward_source":
        await _do_forward_broadcast(update, context)
        return

    if state == "waiting_add_service":
        await _do_add_service_step(update, context)
        return

    if state == "waiting_add_config":
        service_id   = context.user_data.get("config_service_id")
        configs_list = [c.strip() for c in msg.text.strip().split("\n") if c.strip()]
        for cfg in configs_list:
            db.add_config(service_id, cfg)
        context.user_data.clear()
        await msg.reply_text(f"✅ {len(configs_list)} کانفیگ اضافه شد.", reply_markup=kb.admin_back_kb())
        return

    if state == "waiting_search_user":
        context.user_data.clear()
        results = db.search_users(msg.text.strip())
        if not results:
            await msg.reply_text("❌ یافت نشد.", reply_markup=kb.admin_back_kb())
            return
        for u in results[:5]:
            status = "🔴 بن" if u["is_banned"] else "🟢 فعال"
            await msg.reply_text(
                f"👤 *{u['full_name']}*\n🆔 `{u['user_id']}`\n@{u['username'] or '-'}\n{status}",
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=kb.user_action_kb(u["user_id"], bool(u["is_banned"])),
            )
        return

    if state == "waiting_add_channel":
        context.user_data.clear()
        parts = msg.text.split("|")
        if len(parts) != 3:
            await msg.reply_text("❌ فرمت: `@channel | url | عنوان`", parse_mode=ParseMode.MARKDOWN)
            return
        db.add_force_channel(*[p.strip() for p in parts])
        await msg.reply_text("✅ کانال اضافه شد.", reply_markup=kb.admin_back_kb())
        return

    # ── دریافت محتوای broadcast هوشمند ──────────────────────────────
    if state == "bc_waiting_auto":
        await _do_receive_broadcast_auto(update, context)
        return

    # legacy: states قدیمی bc_waiting_* (برای سازگاری)
    if state.startswith("bc_waiting_") and state != "bc_waiting_button":
        await _do_receive_broadcast_auto(update, context)
        return

    if state == "bc_waiting_button":
        await _do_parse_broadcast_buttons(update, context)
        return

    if state == "waiting_add_admin":
        context.user_data.clear()
        raw = msg.text.strip()
        if not raw.isdigit():
            await msg.reply_text("❌ فقط آیدی عددی وارد کنید.", reply_markup=kb.admin_back_kb())
            return
        uid = int(raw)
        try:
            chat = await context.bot.get_chat(uid)
            db.add_admin(uid, chat.username, chat.full_name)
            await msg.reply_text(f"✅ {chat.full_name} ادمین شد.", reply_markup=kb.admin_back_kb())
        except Exception:
            await msg.reply_text("❌ کاربر یافت نشد.", reply_markup=kb.admin_back_kb())
        return

    # ── ویرایش تنظیمات متنی (با حفظ entities) ───────────────────────
    if state.startswith("editing_"):
        key_suffix = state[8:]
        key_map = {
            "welcome": "welcome_msg",
            "terms":   "terms_text",
            "help":    "help_text",
            "channel": "channel_url",
        }
        db_key = key_map.get(key_suffix)
        if db_key:
            # ذخیره متن خام (entities در زمان نمایش از تلگرام خوانده می‌شود)
            value = msg.text or msg.caption or ""
            db.set_setting(db_key, value)
            context.user_data.clear()
            await msg.reply_text("✅ تنظیمات ذخیره شد.", reply_markup=kb.admin_settings_kb())
        else:
            context.user_data.clear()
            await msg.reply_text("❌ خطای ناشناخته.", reply_markup=kb.admin_back_kb())
        return

    if state == "waiting_ticket_reply":
        ticket_id = context.user_data.get("reply_ticket_id")
        user_id   = context.user_data.get("reply_user_id")
        context.user_data.clear()
        if ticket_id and user_id and msg.text:
            db.save_support_message(ticket_id, update.effective_user.id, True, msg.text, msg.message_id)
            try:
                await context.bot.send_message(
                    user_id,
                    f"💬 *پاسخ پشتیبانی (تیکت #{ticket_id}):*\n\n{msg.text}",
                    parse_mode=ParseMode.MARKDOWN,
                    reply_markup=kb.cancel_ticket_kb(),
                )
                await msg.reply_text("✅ پاسخ ارسال شد.", reply_markup=kb.admin_back_kb())
            except Exception:
                await msg.reply_text("❌ ارسال ناموفق.", reply_markup=kb.admin_back_kb())
        return


# ─── توابع کمکی داخلی ─────────────────────────────────────────────────────────

async def _do_forward_broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg  = update.message
    pin  = context.user_data.get("fwd_pin", False)
    context.user_data.clear()

    user_ids   = db.get_all_user_ids()
    status_msg = await msg.reply_text(f"📤 در حال فوروارد به {len(user_ids)} کاربر...")
    sent = failed = pinned = 0

    for uid in user_ids:
        try:
            fwd = await context.bot.forward_message(
                chat_id=uid,
                from_chat_id=msg.chat_id,
                message_id=msg.message_id,
            )
            sent += 1
            if pin:
                try:
                    await context.bot.pin_chat_message(uid, fwd.message_id, disable_notification=True)
                    pinned += 1
                except Exception:
                    pass
        except Exception:
            failed += 1
        await asyncio.sleep(0.05)

    pin_text = f"\n📌 پین شد: {pinned}" if pin else ""
    try:
        await status_msg.edit_text(
            f"✅ فوروارد تمام شد\n✔️ موفق: {sent}\n❌ خطا: {failed}{pin_text}",
            reply_markup=kb.admin_back_kb(),
        )
    except Exception:
        pass


async def _do_add_service_step(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg  = update.message
    step = context.user_data.get("add_service_step", 0)
    svc  = context.user_data.get("new_service", {})

    fields  = ["name", "description", "price", "duration", "traffic"]
    prompts = [
        "✅ نام ثبت شد.\n\n📝 توضیحات سرویس را وارد کنید:",
        "✅ توضیحات ثبت شد.\n\n💰 قیمت (تومان – فقط عدد):",
        "✅ قیمت ثبت شد.\n\n⏱ مدت اعتبار (روز – فقط عدد):",
        "✅ مدت ثبت شد.\n\n📊 حجم ترافیک (مثال: 50GB):",
        None,
    ]

    val   = msg.text.strip()
    field = fields[step]

    if field in ("price", "duration") and not val.isdigit():
        await msg.reply_text("❌ فقط عدد وارد کنید.")
        return

    svc[field] = int(val) if field in ("price", "duration") else val
    context.user_data["new_service"]      = svc
    context.user_data["add_service_step"] = step + 1

    if step + 1 < len(fields):
        await msg.reply_text(prompts[step], parse_mode=ParseMode.MARKDOWN, reply_markup=kb.admin_back_kb())
    else:
        sid = db.add_service(svc["name"], svc["description"], svc["price"], svc["duration"], svc["traffic"])
        context.user_data.clear()
        await msg.reply_text(
            f"✅ سرویس *{svc['name']}* اضافه شد (#{sid})\n\nاز مدیریت سرویس‌ها کانفیگ اضافه کنید.",
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=kb.admin_back_kb(),
        )


async def _do_receive_broadcast_auto(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """دریافت محتوای broadcast – تشخیص خودکار نوع."""
    msg     = update.message
    bc_data = {}
    bc_type = None

    if msg.text:
        bc_type         = "text"
        bc_data["text"]     = msg.text
        bc_data["entities"] = msg.entities

    elif msg.photo:
        bc_type                      = "photo"
        bc_data["file_id"]           = msg.photo[-1].file_id
        bc_data["caption"]           = msg.caption or None
        bc_data["caption_entities"]  = msg.caption_entities

    elif msg.video:
        bc_type                      = "video"
        bc_data["file_id"]           = msg.video.file_id
        bc_data["caption"]           = msg.caption or None
        bc_data["caption_entities"]  = msg.caption_entities

    elif msg.animation:
        bc_type                      = "gif"
        bc_data["file_id"]           = msg.animation.file_id
        bc_data["caption"]           = msg.caption or None
        bc_data["caption_entities"]  = msg.caption_entities

    elif msg.document and msg.document.mime_type == "image/gif":
        bc_type                      = "gif"
        bc_data["file_id"]           = msg.document.file_id
        bc_data["caption"]           = msg.caption or None
        bc_data["caption_entities"]  = msg.caption_entities

    elif msg.sticker:
        bc_type            = "sticker"
        bc_data["file_id"] = msg.sticker.file_id

    else:
        await msg.reply_text(
            "❌ این نوع محتوا پشتیبانی نمی‌شود.\nلطفاً متن، عکس، ویدیو، گیف یا استیکر ارسال کنید.",
            reply_markup=kb.admin_back_kb(),
        )
        return

    context.user_data["bc_type"] = bc_type
    context.user_data["bc_data"] = bc_data
    context.user_data["state"]   = None

    type_labels = {
        "text": "📝 متن", "photo": "🖼 عکس", "video": "🎥 ویدیو",
        "gif": "📹 گیف", "sticker": "🎭 استیکر",
    }
    await msg.reply_text(
        f"✅ محتوا دریافت شد: *{type_labels.get(bc_type, bc_type)}*\n\nتنظیمات ارسال را انجام دهید:",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=kb.broadcast_options_kb(context.user_data.get("bc_pin", False)),
    )


async def _do_parse_broadcast_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    context.user_data["state"] = None
    buttons = context.user_data.get("bc_buttons", [])
    lines = msg.text.strip().split("\n")
    current_row = []

    for line in lines:
        line = line.strip()
        if not line:
            continue
        if line == "---":
            if current_row:
                buttons.append(current_row)
                current_row = []
            continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) < 2:
            continue
        btn = {
            "text":  parts[0],
            "type":  parts[1] if len(parts) > 1 else "url",
            "value": parts[2] if len(parts) > 2 else "",
        }
        current_row.append(btn)

    if current_row:
        buttons.append(current_row)

    context.user_data["bc_buttons"] = buttons
    total = sum(len(r) for r in buttons)
    await msg.reply_text(
        f"✅ {total} دکمه در {len(buttons)} ردیف اضافه شد.",
        reply_markup=kb.broadcast_options_kb(context.user_data.get("bc_pin", False)),
    )

"""
bot.py  –  نقطه ورود اصلی ربات (نسخه ۴)
"""
import logging
from telegram import Update
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, filters
)
from config import BOT_TOKEN
from handlers import user_handlers as UH
from handlers import admin_handlers as AH
from handlers import payment_handlers as PH

logging.basicConfig(
    format='%(asctime)s – %(name)s – %(levelname)s – %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


async def error_handler(update: object, context) -> None:
    logger.error("Exception while handling an update:", exc_info=context.error)


def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_error_handler(error_handler)

    # ── Commands ───────────────────────────────────────────────────
    app.add_handler(CommandHandler("start", UH.start))
    app.add_handler(CommandHandler("admin", AH.admin_panel))

    # ── User callbacks ─────────────────────────────────────────────
    app.add_handler(CallbackQueryHandler(UH.main_menu_cb,         pattern="^main_menu$"))
    app.add_handler(CallbackQueryHandler(UH.terms_page_cb,        pattern="^terms_page$"))
    app.add_handler(CallbackQueryHandler(UH.accept_terms_cb,      pattern="^accept_terms$"))
    app.add_handler(CallbackQueryHandler(UH.help_page_cb,         pattern="^help_page$"))
    app.add_handler(CallbackQueryHandler(UH.my_account_cb,        pattern="^my_account$"))
    app.add_handler(CallbackQueryHandler(UH.my_configs_cb,        pattern="^my_configs$"))
    app.add_handler(CallbackQueryHandler(UH.services_list_cb,     pattern="^services$"))
    app.add_handler(CallbackQueryHandler(UH.buy_service_cb,       pattern="^buy_\\d+$"))
    app.add_handler(CallbackQueryHandler(UH.out_of_stock_cb,      pattern="^out_of_stock$"))
    app.add_handler(CallbackQueryHandler(UH.support_menu_cb,      pattern="^support_menu$"))
    app.add_handler(CallbackQueryHandler(UH.open_ticket_cb,       pattern="^open_ticket$"))
    app.add_handler(CallbackQueryHandler(UH.close_ticket_user_cb, pattern="^close_ticket$"))

    # ── Payment callbacks ──────────────────────────────────────────
    app.add_handler(CallbackQueryHandler(PH.submit_receipt_cb,  pattern="^submit_receipt_\\d+$"))
    app.add_handler(CallbackQueryHandler(PH.cancel_payment_cb,  pattern="^cancel_payment$"))
    app.add_handler(CallbackQueryHandler(PH.approve_payment_cb, pattern="^approve_\\d+$"))
    app.add_handler(CallbackQueryHandler(PH.reject_payment_cb,  pattern="^reject_\\d+$"))

    # ── Admin panel callbacks ──────────────────────────────────────
    app.add_handler(CallbackQueryHandler(AH.admin_panel_cb,       pattern="^admin_panel$"))
    app.add_handler(CallbackQueryHandler(AH.statistics_cb,        pattern="^statistics$"))
    app.add_handler(CallbackQueryHandler(AH.toggle_bot_cb,        pattern="^toggle_bot$"))
    app.add_handler(CallbackQueryHandler(AH.admin_services_cb,    pattern="^admin_services$"))
    app.add_handler(CallbackQueryHandler(AH.add_service_cb,       pattern="^add_service$"))
    app.add_handler(CallbackQueryHandler(AH.manage_service_cb,    pattern="^manage_svc_\\d+$"))
    app.add_handler(CallbackQueryHandler(AH.add_config_cb,        pattern="^add_config_\\d+$"))
    app.add_handler(CallbackQueryHandler(AH.list_configs_cb,      pattern="^list_configs_\\d+$"))
    app.add_handler(CallbackQueryHandler(AH.delete_service_cb,    pattern="^del_service_\\d+$"))

    # رسیدها (اصلی + صفحه‌بندی)
    app.add_handler(CallbackQueryHandler(AH.pending_payments_cb,  pattern="^pending_payments$"))
    app.add_handler(CallbackQueryHandler(AH.pending_payments_cb,  pattern="^pending_page_\\d+$"))

    # Broadcast – هوشمند (یک دکمه)
    app.add_handler(CallbackQueryHandler(AH.broadcast_menu_cb,    pattern="^broadcast_menu$"))
    app.add_handler(CallbackQueryHandler(AH.broadcast_type_cb,    pattern="^bc_auto$"))
    app.add_handler(CallbackQueryHandler(AH.bc_toggle_pin_cb,     pattern="^bc_toggle_pin$"))
    app.add_handler(CallbackQueryHandler(AH.bc_add_button_cb,     pattern="^bc_add_button$"))
    app.add_handler(CallbackQueryHandler(AH.bc_send_cb,           pattern="^bc_send$"))

    # Forward broadcast
    app.add_handler(CallbackQueryHandler(AH.forward_broadcast_cb, pattern="^forward_broadcast$"))
    app.add_handler(CallbackQueryHandler(AH.fwd_toggle_pin_cb,    pattern="^fwd_toggle_pin$"))

    # Force join
    app.add_handler(CallbackQueryHandler(AH.forced_join_cb,       pattern="^forced_join$"))
    app.add_handler(CallbackQueryHandler(AH.add_channel_cb,       pattern="^add_channel$"))
    app.add_handler(CallbackQueryHandler(AH.del_channel_cb,       pattern="^del_channel_\\d+$"))

    # Users (با صفحه‌بندی)
    app.add_handler(CallbackQueryHandler(AH.users_list_cb,        pattern="^users_list$"))
    app.add_handler(CallbackQueryHandler(AH.users_list_cb,        pattern="^users_list_\\d+$"))
    app.add_handler(CallbackQueryHandler(AH.search_user_cb,       pattern="^search_user$"))
    app.add_handler(CallbackQueryHandler(AH.ban_user_action_cb,   pattern="^ban_\\d+$"))
    app.add_handler(CallbackQueryHandler(AH.unban_user_action_cb, pattern="^unban_\\d+$"))

    # Active subscriptions (با صفحه‌بندی)
    app.add_handler(CallbackQueryHandler(AH.active_subs_cb,       pattern="^active_subs$"))
    app.add_handler(CallbackQueryHandler(AH.active_subs_cb,       pattern="^active_subs_\\d+$"))

    # Admin management
    app.add_handler(CallbackQueryHandler(AH.admin_manage_cb,      pattern="^admin_manage$"))
    app.add_handler(CallbackQueryHandler(AH.add_admin_cb,         pattern="^add_admin$"))
    app.add_handler(CallbackQueryHandler(AH.del_admin_cb,         pattern="^del_admin_\\d+$"))

    # Settings
    app.add_handler(CallbackQueryHandler(AH.admin_settings_cb,    pattern="^admin_settings$"))
    app.add_handler(CallbackQueryHandler(AH.edit_text_setting_cb, pattern="^edit_(welcome|terms|help|channel)$"))

    # Support tickets
    app.add_handler(CallbackQueryHandler(AH.reply_ticket_cb,      pattern="^reply_ticket_\\d+_\\d+$"))
    app.add_handler(CallbackQueryHandler(AH.close_ticket_admin_cb,pattern="^close_ticket_\\d+$"))
    app.add_handler(CallbackQueryHandler(AH.open_tickets_cb,      pattern="^open_tickets$"))
    app.add_handler(CallbackQueryHandler(AH.view_ticket_cb,       pattern="^view_ticket_\\d+$"))

    # Noop
    app.add_handler(CallbackQueryHandler(
        lambda u, c: u.callback_query.answer(), pattern="^noop$"
    ))

    # ── Message handlers ───────────────────────────────────────────
    # عکس: رسید کاربر یا broadcast ادمین
    app.add_handler(MessageHandler(
        filters.PHOTO & ~filters.COMMAND,
        _photo_router
    ))
    # ویدیو
    app.add_handler(MessageHandler(
        filters.VIDEO & ~filters.COMMAND,
        _media_admin_router
    ))
    # گیف
    app.add_handler(MessageHandler(
        filters.ANIMATION & ~filters.COMMAND,
        _media_admin_router
    ))
    # استیکر
    app.add_handler(MessageHandler(
        filters.Sticker.ALL & ~filters.COMMAND,
        _media_admin_router
    ))
    # فوروارد
    app.add_handler(MessageHandler(
        filters.FORWARDED & ~filters.COMMAND,
        _media_admin_router
    ))
    # متن
    app.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND,
        UH.text_router
    ))

    logger.info("🤖 V2Ray Bot v4 started...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


async def _photo_router(update: Update, context):
    """عکس: رسید کاربر یا broadcast ادمین."""
    from helpers import is_admin
    state = context.user_data.get("state", "")

    if is_admin(update.effective_user.id) and state and state.startswith(("bc_waiting_", "waiting_forward")):
        from handlers.admin_handlers import admin_text_router
        await admin_text_router(update, context)
        return

    await PH.receipt_photo_handler(update, context)


async def _media_admin_router(update: Update, context):
    """ویدیو / گیف / استیکر / فوروارد → ادمین broadcast یا forward."""
    from helpers import is_admin
    if not is_admin(update.effective_user.id):
        return

    state = context.user_data.get("state", "")
    if state and state.startswith(("bc_waiting_", "waiting_forward")):
        from handlers.admin_handlers import admin_text_router
        await admin_text_router(update, context)


if __name__ == "__main__":
    main()

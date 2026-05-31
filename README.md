# 🤖 V2Ray Telegram Bot

ربات تلگرام برای مدیریت و فروش سرویس‌های V2Ray با پنل ادمین کامل

## ⚡ نصب سریع

```bash
# کلون کردن پروژه
git clone https://github.com/yourusername/v2ray_bot.git
cd v2ray_bot

# نصب وابستگی‌ها
pip install -r requirements.txt

# تنظیم کانفیگ
cp config.example.py config.py
# فایل config.py را ویرایش کنید

# اجرای ربات
python bot.py
```

## 🔧 تنظیمات اولیه

در فایل `config.py` موارد زیر را تنظیم کنید:

| پارامتر | توضیحات | نحوه دریافت |
|---------|---------|-------------|
| `BOT_TOKEN` | توکن ربات | @BotFather |
| `OWNER_ID` | آیدی عددی مالک | @userinfobot |
| `RECEIPT_GROUP_ID` | آیدی گروه رسیدها | @RawDataBot در گروه |
| `CARD_NUMBER` | شماره کارت | - |
| `SUPPORT_USERNAME` | یوزرنیم پشتیبانی | با @ |

## 📋 امکانات

**کاربران:**
- ثبت‌نام و خرید سرویس
- ارسال رسید پرداخت
- دریافت کانفیگ V2Ray
- تیکت پشتیبانی

**ادمین:**
- مدیریت سرویس‌ها و کانفیگ‌ها
- تایید/رد پرداخت‌ها
- ارسال پیام همگانی
- مدیریت کاربران (بن/آنبن)
- مشاهده اشتراک‌های فعال
- عضویت اجباری در کانال

## 🗂️ ساختار پروژه

```
v2ray_bot/
├── bot.py                    # فایل اصلی
├── config.py                 # تنظیمات
├── database.py               # دیتابیس
├── helpers.py                # توابع کمکی
├── keyboards.py              # کیبوردها
└── handlers/
    ├── user_handlers.py      # هندلرهای کاربر
    ├── admin_handlers.py     # هندلرهای ادمین
    └── payment_handlers.py   # هندلرهای پرداخت
```

## 🚀 دستورات

- `/start` - شروع ربات
- `/admin` - پنل ادمین (فقط مالک)

## 📝 لایسنس

MIT License

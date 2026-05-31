# 🚀 V2Ray Sales Bot

<div align="center">

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![Telegram Bot API](https://img.shields.io/badge/Telegram%20Bot%20API-20.0+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Status](https://img.shields.io/badge/Status-Active-success.svg)

**ربات تلگرام حرفه‌ای برای فروش خودکار کانفیگ‌های V2Ray**

[ویژگی‌ها](#-ویژگی‌ها) • [نصب](#-نصب-و-راه‌اندازی) • [پیکربندی](#-پیکربندی) • [استفاده](#-نحوه-استفاده) • [مستندات](#-مستندات)

</div>

---

## 📋 فهرست مطالب

- [درباره پروژه](#-درباره-پروژه)
- [ویژگی‌ها](#-ویژگی‌ها)
- [پیش‌نیازها](#-پیش‌نیازها)
- [نصب و راه‌اندازی](#-نصب-و-راه‌اندازی)
- [پیکربندی](#-پیکربندی)
- [نحوه استفاده](#-نحوه-استفاده)
- [ساختار پروژه](#-ساختار-پروژه)
- [مستندات API](#-مستندات-api)
- [مشارکت](#-مشارکت)
- [لایسنس](#-لایسنس)

---

## 🎯 درباره پروژه

**V2Ray Sales Bot** یک ربات تلگرام پیشرفته و کاملاً خودکار برای فروش کانفیگ‌های V2Ray است. این ربات با استفاده از Python و کتابخانه python-telegram-bot نوشته شده و تمامی فرآیند فروش از انتخاب سرویس تا تحویل کانفیگ را به صورت خودکار مدیریت می‌کند.

### 🌟 چرا این ربات؟

- ✅ **کاملاً خودکار**: از سفارش تا تحویل، همه چیز خودکار است
- ✅ **رابط کاربری زیبا**: دکمه‌های شیشه‌ای و منوهای کاربرپسند
- ✅ **مدیریت حرفه‌ای**: پنل ادمین قدرتمند با امکانات گسترده
- ✅ **امنیت بالا**: سیستم احراز هویت و مدیریت دسترسی
- ✅ **پشتیبانی یکپارچه**: سیستم تیکتینگ داخلی
- ✅ **گزارش‌دهی دقیق**: آمار و گزارش‌های کامل

---

## ✨ ویژگی‌ها

### 👥 بخش کاربران

- 🛒 **خرید آسان سرویس**
  - مشاهده لیست سرویس‌های موجود با قیمت و موجودی
  - انتخاب سرویس و مشاهده جزئیات کامل
  - ارسال رسید پرداخت (عکس)
  - دریافت خودکار کانفیگ پس از تأیید

- 👤 **مدیریت حساب کاربری**
  - مشاهده اطلاعات حساب
  - لیست کانفیگ‌های خریداری شده
  - تاریخ انقضا و حجم ترافیک

- 🆘 **پشتیبانی**
  - ارتباط مستقیم با پشتیبان
  - سیستم تیکتینگ داخلی
  - پیگیری وضعیت تیکت‌ها

- 📖 **اطلاعات**
  - راهنمای استفاده
  - قوانین و مقررات
  - لینک کانال

### 🛠 پنل مدیریت (ادمین)

#### 📦 مدیریت سرویس‌ها
- ➕ افزودن سرویس جدید (نام، قیمت، مدت، ترافیک)
- ✏️ ویرایش سرویس‌های موجود
- 🗑 حذف/غیرفعال‌سازی سرویس
- 📊 مشاهده موجودی هر سرویس

#### 🔗 مدیریت کانفیگ‌ها
- ➕ افزودن کانفیگ (تکی یا دسته‌جمعی)
- 📋 مشاهده لیست کانفیگ‌های هر سرویس
- 🔍 فیلتر کانفیگ‌های فروخته شده/موجود
- 🗑 حذف کانفیگ‌های غیرفعال

#### 🧾 مدیریت رسیدها
- 📥 دریافت رسیدها در گروه مدیریت
- ✅ تأیید رسید و ارسال خودکار کانفیگ
- ❌ رد رسید با اطلاع‌رسانی به کاربر
- 🔗 لینک مستقیم به پیام رسید در گروه
- 📄 صفحه‌بندی رسیدهای در انتظار

#### 📢 ارسال همگانی هوشمند
- 📝 ارسال پیام متنی (با حفظ فرمت‌بندی)
- 🖼 ارسال عکس (با کپشن)
- 🎥 ارسال ویدیو
- 🎬 ارسال گیف/انیمیشن
- 🎭 ارسال استیکر
- 🔘 افزودن دکمه‌های شیشه‌ای (URL, Callback, Copy Text)
- 📌 پین خودکار پیام
- ↪️ فوروارد همگانی

#### 👥 مدیریت کاربران
- 📊 لیست تمام کاربران (با صفحه‌بندی)
- 🔍 جستجوی کاربر (نام، یوزرنیم، آیدی)
- 🚫 بن/آنبن کاربر
- 📋 مشاهده اشتراک‌های فعال
- 📈 آمار کاربران

#### 🔒 جوین اجباری
- ➕ افزودن کانال برای جوین اجباری
- 🔗 مدیریت لینک‌ها و عناوین
- ✅ بررسی خودکار عضویت کاربر
- 🗑 حذف کانال‌ها

#### 🛡 مدیریت ادمین‌ها
- ➕ افزودن ادمین جدید
- 🗑 حذف ادمین
- 📋 لیست ادمین‌های فعال
- 🔐 سطوح دسترسی (Owner/Admin)

#### 🎫 مدیریت تیکت‌های پشتیبانی
- 📥 مشاهده تیکت‌های باز
- 👁 نمایش جزئیات و پیام‌های تیکت
- 💬 پاسخ به تیکت
- 🔒 بستن تیکت با اطلاع‌رسانی به کاربر
- 📊 شمارش پیام‌های هر تیکت

#### ⚙️ تنظیمات
- ✏️ ویرایش متن خوش‌آمدگویی
- 📋 ویرایش قوانین
- 📖 ویرایش راهنما
- 🔗 تنظیم لینک کانال
- 🤖 خاموش/روشن کردن ربات

---

## 🔧 پیش‌نیازها

قبل از نصب، مطمئن شوید که موارد زیر را نصب کرده‌اید:

- **Python 3.9 یا بالاتر**
- **pip** (مدیر بسته‌های Python)
- **Git** (اختیاری، برای clone کردن)

---

## 📥 نصب و راه‌اندازی

### 1️⃣ دانلود پروژه

```bash
# با استفاده از Git
git clone https://github.com/yourusername/v2ray-sales-bot.git
cd v2ray-sales-bot

# یا دانلود مستقیم ZIP و استخراج آن
```

### 2️⃣ نصب وابستگی‌ها

```bash
pip install -r requirements.txt
```

**محتویات `requirements.txt`:**
```
python-telegram-bot==20.7
```

### 3️⃣ پیکربندی ربات

فایل `config.py` را ویرایش کنید:

```python
# توکن ربات تلگرام (از @BotFather دریافت کنید)
BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"

# آیدی عددی مالک ربات
OWNER_ID = 123456789

# آیدی گروه مدیریت (برای دریافت رسیدها)
RECEIPT_GROUP_ID = -100123456789

# اطلاعات پرداخت
CARD_NUMBER = "6037-9977-XXXX-XXXX"
CARD_HOLDER = "نام صاحب کارت"

# یوزرنیم پشتیبانی
SUPPORT_USERNAME = "@your_support"

# لینک کانال
CHANNEL_URL = "https://t.me/your_channel"
```

### 4️⃣ راه‌اندازی ربات

```bash
python bot.py
```

اگر همه چیز درست باشد، پیام زیر را خواهید دید:
```
🤖 V2Ray Bot v4 started...
```

---

## ⚙️ پیکربندی

### 🔑 دریافت توکن ربات

1. به [@BotFather](https://t.me/BotFather) در تلگرام پیام دهید
2. دستور `/newbot` را ارسال کنید
3. نام و یوزرنیم ربات را وارد کنید
4. توکن دریافتی را در `config.py` قرار دهید

### 👤 پیدا کردن آیدی عددی

1. به [@userinfobot](https://t.me/userinfobot) پیام دهید
2. آیدی عددی خود را دریافت کنید
3. آن را در `OWNER_ID` قرار دهید

### 📢 تنظیم گروه مدیریت

1. یک گروه جدید بسازید
2. ربات را به گروه اضافه کنید و ادمین کنید
3. به [@RawDataBot](https://t.me/RawDataBot) در گروه پیام دهید
4. آیدی گروه (با `-100` در ابتدا) را کپی کنید
5. آن را در `RECEIPT_GROUP_ID` قرار دهید

---

## 📱 نحوه استفاده

### برای کاربران

1. **شروع**: دستور `/start` را ارسال کنید
2. **قوانین**: قوانین را بخوانید و بپذیرید
3. **خرید**: از منو "🛒 خرید سرویس" را انتخاب کنید
4. **انتخاب**: سرویس مورد نظر را انتخاب کنید
5. **پرداخت**: مبلغ را واریز و رسید را ارسال کنید
6. **دریافت**: پس از تأیید ادمین، کانفیگ را دریافت کنید

### برای ادمین‌ها

1. **ورود**: دستور `/admin` را ارسال کنید
2. **سرویس**: از "📦 مدیریت سرویس‌ها" سرویس‌های خود را اضافه کنید
3. **کانفیگ**: برای هر سرویس، کانفیگ‌ها را اضافه کنید
4. **رسیدها**: رسیدها را در گروه مدیریت تأیید یا رد کنید
5. **پشتیبانی**: به تیکت‌های کاربران پاسخ دهید

---

## 📁 ساختار پروژه

```
v2ray-sales-bot/
│
├── bot.py                      # نقطه ورود اصلی
├── config.py                   # تنظیمات و پیکربندی
├── database.py                 # مدیریت پایگاه داده SQLite
├── keyboards.py                # دکمه‌های شیشه‌ای
├── helpers.py                  # توابع کمکی
│
├── handlers/                   # هندلرهای ربات
│   ├── __init__.py
│   ├── user_handlers.py        # هندلرهای کاربران
│   ├── admin_handlers.py       # هندلرهای ادمین
│   └── payment_handlers.py     # هندلرهای پرداخت
│
├── v2ray_bot.db               # پایگاه داده (ایجاد خودکار)
├── requirements.txt           # وابستگی‌ها
└── README.md                  # این فایل
```

---

## 🗄️ ساختار دیتابیس

### جداول اصلی:

#### `users` - کاربران
```sql
- user_id (PK)
- username
- full_name
- is_banned
- terms_accepted
- joined_at
```

#### `services` - سرویس‌ها
```sql
- id (PK)
- name
- description
- price
- duration
- traffic
- is_active
```

#### `configs` - کانفیگ‌ها
```sql
- id (PK)
- service_id (FK)
- config
- is_sold
- order_id
```

#### `orders` - سفارشات
```sql
- id (PK)
- user_id (FK)
- service_id (FK)
- status
- receipt_file
- receipt_type
- group_msg_id
- created_at
- approved_at
- expires_at
- config_id
```

#### `support_tickets` - تیکت‌های پشتیبانی
```sql
- id (PK)
- user_id (FK)
- status
- created_at
```

#### `support_messages` - پیام‌های تیکت
```sql
- id (PK)
- ticket_id (FK)
- sender_id
- is_admin
- message_id
- text
- created_at
```

---

## 🎨 ویژگی‌های پیشرفته

### 🔄 سیستم صفحه‌بندی
- لیست کاربران
- رسیدهای در انتظار
- اشتراک‌های فعال

### 🎯 ارسال همگانی هوشمند
- تشخیص خودکار نوع محتوا
- حفظ فرمت‌بندی (Bold, Italic, Spoiler, ...)
- دکمه‌های شیشه‌ای سفارشی
- پین خودکار

### 🔐 امنیت
- سیستم احراز هویت چندسطحی (Owner/Admin/User)
- بررسی دسترسی در هر عملیات
- جلوگیری از دسترسی غیرمجاز

### 📊 گزارش‌دهی
- لاگ کامل عملیات
- پیگیری خطاها
- آمار فروش

---

## 🔍 عیب‌یابی

### ربات استارت نمی‌شود
```bash
# بررسی نصب وابستگی‌ها
pip install -r requirements.txt

# بررسی توکن ربات
# مطمئن شوید BOT_TOKEN در config.py صحیح است
```

### رسیدها در گروه نمایش داده نمی‌شوند
```bash
# بررسی کنید:
1. ربات در گروه ادمین است
2. RECEIPT_GROUP_ID صحیح است (با -100 شروع می‌شود)
3. ربات اجازه ارسال پیام دارد
```

### خطای دیتابیس
```bash
# حذف و ایجاد مجدد دیتابیس
rm v2ray_bot.db
python bot.py
```

---

## 🤝 مشارکت

مشارکت شما در بهبود این پروژه بسیار ارزشمند است!

### نحوه مشارکت:

1. **Fork** کنید
2. یک **Branch** جدید بسازید (`git checkout -b feature/AmazingFeature`)
3. تغییرات خود را **Commit** کنید (`git commit -m 'Add some AmazingFeature'`)
4. به Branch خود **Push** کنید (`git push origin feature/AmazingFeature`)
5. یک **Pull Request** باز کنید

### راهنمای کدنویسی:

- از **PEP 8** پیروی کنید
- کامنت‌های فارسی برای توضیح کد
- Docstring برای توابع مهم
- تست کردن قبل از Pull Request

---

## 📝 تغییرات نسخه‌ها

### نسخه 4.0 (آخرین نسخه)
- ✨ سیستم تیکتینگ پیشرفته
- 🎨 بهبود رابط کاربری
- 🔧 رفع باگ‌های اطلاع‌رسانی
- 📊 صفحه‌بندی لیست‌ها
- 🚀 بهینه‌سازی عملکرد

### نسخه 3.0
- 📢 ارسال همگانی هوشمند
- 🔗 لینک مستقیم به رسیدها
- 🎯 دکمه‌های شیشه‌ای سفارشی

### نسخه 2.0
- 🛠 پنل ادمین کامل
- 📦 مدیریت سرویس‌ها
- 🔒 جوین اجباری

### نسخه 1.0
- 🎉 انتشار اولیه
- 🛒 سیستم خرید پایه
- 👥 مدیریت کاربران

---

## 📞 پشتیبانی

اگر سوال یا مشکلی دارید:

- 📧 **ایمیل**: your.email@example.com
- 💬 **تلگرام**: [@your_username](https://t.me/your_username)
- 🐛 **گزارش باگ**: [Issues](https://github.com/yourusername/v2ray-sales-bot/issues)
- 💡 **پیشنهادات**: [Discussions](https://github.com/yourusername/v2ray-sales-bot/discussions)

---

## 📜 لایسنس

این پروژه تحت لایسنس **MIT** منتشر شده است - فایل [LICENSE](LICENSE) را برای جزئیات بیشتر مشاهده کنید.

```
MIT License

Copyright (c) 2024 Your Name

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 🌟 ستاره‌دهی

اگر این پروژه برای شما مفید بود، لطفاً یک ⭐️ به آن بدهید!

---

## 🙏 تشکر

از تمام کسانی که در توسعه این پروژه مشارکت کرده‌اند، تشکر می‌کنیم:

- [python-telegram-bot](https://github.com/python-telegram-bot/python-telegram-bot) - کتابخانه عالی Telegram Bot
- جامعه توسعه‌دهندگان Python
- تمام کاربران و تست‌کنندگان

---

<div align="center">

**ساخته شده با ❤️ برای جامعه ایرانی**

[⬆ بازگشت به بالا](#-v2ray-sales-bot)

</div>

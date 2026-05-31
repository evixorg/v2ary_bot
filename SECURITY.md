# 🔒 سیاست امنیتی

امنیت **V2Ray Sales Bot** برای ما بسیار مهم است. این سند راهنمای گزارش آسیب‌پذیری‌های امنیتی را ارائه می‌دهد.

---

## 🛡️ نسخه‌های پشتیبانی شده

ما فقط از آخرین نسخه major پشتیبانی امنیتی ارائه می‌دهیم.

| نسخه | پشتیبانی شده |
| ------- | ------------------ |
| 4.x.x   | ✅ بله             |
| 3.x.x   | ⚠️ تا 2024-06-01   |
| 2.x.x   | ❌ خیر             |
| 1.x.x   | ❌ خیر             |
| < 1.0   | ❌ خیر             |

---

## 🚨 گزارش آسیب‌پذیری

### ⚠️ لطفاً آسیب‌پذیری‌های امنیتی را به صورت عمومی گزارش نکنید!

اگر آسیب‌پذیری امنیتی پیدا کردید، لطفاً آن را به صورت خصوصی گزارش دهید.

### 📧 نحوه گزارش

**ایمیل**: security@example.com

**تلگرام**: [@security_contact](https://t.me/security_contact)

### 📝 اطلاعات مورد نیاز

لطفاً در گزارش خود موارد زیر را شامل کنید:

1. **توضیح آسیب‌پذیری**
   - توضیح واضح و دقیق از مشکل
   - نوع آسیب‌پذیری (مثلاً SQL Injection, XSS, ...)

2. **مراحل بازتولید**
   - مراحل دقیق برای بازتولید مشکل
   - کد نمونه (در صورت امکان)
   - اسکرین‌شات یا ویدیو (در صورت نیاز)

3. **تأثیر**
   - چه کسانی تحت تأثیر قرار می‌گیرند؟
   - چه اطلاعاتی در معرض خطر است؟
   - سطح شدت (Critical, High, Medium, Low)

4. **محیط**
   - نسخه ربات
   - نسخه Python
   - سیستم عامل

5. **راه‌حل پیشنهادی** (اختیاری)
   - اگر راه‌حلی در ذهن دارید، با ما در میان بگذارید

### 📋 الگوی گزارش

```markdown
**عنوان**: [نوع آسیب‌پذیری] توضیح کوتاه

**شدت**: Critical / High / Medium / Low

**توضیحات**:
[توضیح دقیق آسیب‌پذیری]

**مراحل بازتولید**:
1. [مرحله 1]
2. [مرحله 2]
3. [مرحله 3]

**تأثیر**:
[توضیح تأثیر و خطرات احتمالی]

**محیط**:
- نسخه ربات: 4.0.0
- Python: 3.9.7
- OS: Ubuntu 20.04

**راه‌حل پیشنهادی**:
[راه‌حل پیشنهادی شما]
```

---

## ⏱️ زمان پاسخ‌دهی

ما متعهد هستیم که:

- **24 ساعت**: تأیید دریافت گزارش
- **72 ساعت**: ارزیابی اولیه و تعیین شدت
- **7 روز**: ارائه برنامه رفع مشکل
- **30 روز**: انتشار وصله امنیتی (برای مشکلات Critical/High)

---

## 🔐 بهترین شیوه‌های امنیتی

### برای کاربران

#### 1. محافظت از توکن ربات
```python
# ❌ بد - توکن در کد
BOT_TOKEN = "123456789:ABCdefGHIjklMNOpqrsTUVwxyz"

# ✅ خوب - توکن در متغیر محیطی
import os
BOT_TOKEN = os.getenv("BOT_TOKEN")
```

#### 2. محافظت از فایل config.py
```bash
# اضافه کردن به .gitignore
echo "config.py" >> .gitignore

# تنظیم دسترسی فایل
chmod 600 config.py
```

#### 3. استفاده از HTTPS
```python
# همیشه از HTTPS استفاده کنید
WEBHOOK_URL = "https://yourdomain.com/webhook"  # ✅
# نه HTTP
WEBHOOK_URL = "http://yourdomain.com/webhook"   # ❌
```

#### 4. به‌روزرسانی منظم
```bash
# بررسی به‌روزرسانی‌ها
pip list --outdated

# به‌روزرسانی وابستگی‌ها
pip install --upgrade python-telegram-bot
```

#### 5. بکاپ منظم
```bash
# بکاپ دیتابیس
cp v2ray_bot.db v2ray_bot.db.backup

# بکاپ خودکار (cron)
0 2 * * * cp /path/to/v2ray_bot.db /path/to/backup/
```

### برای توسعه‌دهندگان

#### 1. اعتبارسنجی ورودی
```python
# ✅ همیشه ورودی کاربر را اعتبارسنجی کنید
def process_user_input(text: str):
    if not text or len(text) > 1000:
        raise ValueError("ورودی نامعتبر")

    # پاکسازی ورودی
    clean_text = text.strip()
    return clean_text
```

#### 2. جلوگیری از SQL Injection
```python
# ❌ بد - رشته‌سازی مستقیم
query = f"SELECT * FROM users WHERE user_id = {user_id}"

# ✅ خوب - استفاده از parameterized queries
query = "SELECT * FROM users WHERE user_id = ?"
cursor.execute(query, (user_id,))
```

#### 3. مدیریت خطا
```python
# ✅ مدیریت صحیح خطاها
try:
    result = risky_operation()
except Exception as e:
    logger.error(f"خطا: {e}")
    # اطلاعات حساس را لاگ نکنید
    await update.message.reply_text("خطایی رخ داد")
```

#### 4. محدودیت نرخ (Rate Limiting)
```python
# ✅ محدود کردن تعداد درخواست‌ها
from functools import wraps
from time import time

def rate_limit(max_calls: int, time_frame: int):
    calls = {}

    def decorator(func):
        @wraps(func)
        async def wrapper(update, context):
            user_id = update.effective_user.id
            now = time()

            if user_id in calls:
                calls[user_id] = [t for t in calls[user_id] if now - t < time_frame]
                if len(calls[user_id]) >= max_calls:
                    await update.message.reply_text("تعداد درخواست‌های شما زیاد است")
                    return
            else:
                calls[user_id] = []

            calls[user_id].append(now)
            return await func(update, context)

        return wrapper
    return decorator
```

---

## 🔍 آسیب‌پذیری‌های شناخته شده

### نسخه 4.0.0
- هیچ آسیب‌پذیری شناخته شده‌ای وجود ندارد ✅

### نسخه‌های قدیمی
برای مشاهده آسیب‌پذیری‌های رفع شده، به [CHANGELOG.md](CHANGELOG.md) مراجعه کنید.

---

## 🏆 برنامه پاداش باگ

ما از محققان امنیتی که به ما کمک می‌کنند، قدردانی می‌کنیم!

### پاداش‌ها

| شدت | پاداش |
|---------|--------|
| Critical | $500 |
| High | $250 |
| Medium | $100 |
| Low | $50 |

### شرایط
- آسیب‌پذیری باید جدید باشد
- گزارش باید کامل و دقیق باشد
- باید به صورت خصوصی گزارش شود
- نباید قبلاً گزارش شده باشد

---

## 📜 افشای مسئولانه

ما از اصول **افشای مسئولانه** پیروی می‌کنیم:

1. **گزارش خصوصی**: آسیب‌پذیری به صورت خصوصی گزارش می‌شود
2. **تأیید**: ما گزارش را تأیید می‌کنیم
3. **رفع**: مشکل را رفع می‌کنیم
4. **وصله**: وصله امنیتی منتشر می‌کنیم
5. **افشا**: پس از رفع، جزئیات به صورت عمومی منتشر می‌شود

### زمان‌بندی افشا
- **90 روز**: حداکثر زمان برای رفع مشکل
- پس از رفع، جزئیات به صورت عمومی منتشر می‌شود
- در صورت توافق، می‌توان زمان را تمدید کرد

---

## 🔗 منابع امنیتی

### راهنماها
- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [Python Security Best Practices](https://python.readthedocs.io/en/stable/library/security_warnings.html)
- [Telegram Bot Security](https://core.telegram.org/bots/security)

### ابزارها
- [Bandit](https://github.com/PyCQA/bandit) - بررسی امنیتی کد Python
- [Safety](https://github.com/pyupio/safety) - بررسی آسیب‌پذیری‌های وابستگی‌ها
- [pip-audit](https://github.com/pypa/pip-audit) - ممیزی امنیتی بسته‌ها

---

## 📞 تماس با ما

برای مسائل امنیتی:

- 📧 **ایمیل**: security@example.com
- 💬 **تلگرام**: [@security_contact](https://t.me/security_contact)
- 🔐 **PGP Key**: [دانلود کلید عمومی](https://example.com/pgp-key.asc)

برای سایر موارد:
- 💡 **Issues**: [GitHub Issues](https://github.com/yourusername/v2ray-sales-bot/issues)
- 💬 **Discussions**: [GitHub Discussions](https://github.com/yourusername/v2ray-sales-bot/discussions)

---

## 🙏 تشکر

از تمام محققان امنیتی که به بهبود امنیت این پروژه کمک کرده‌اند، تشکر می‌کنیم:

- [لیست محققان امنیتی](SECURITY_RESEARCHERS.md)

---

<div align="center">

**امنیت مسئولیت همه ماست! 🔒**

[بازگشت به README](README.md)

</div>

Python

import telebot
from telebot import types
import sqlite3
import hashlib
import secrets
import re
import random
import os
from datetime import datetime

# =========================
# SETTINGS
# =========================

API_TOKEN = "9169988926:AAHGhjH_JysN34Kfx1dTcExRP6uu_JPF6rs"
ADMIN_ID = 7433018409
SUPPORT_USER = "taimyt894"

bot = telebot.TeleBot(API_TOKEN)

DB = "bot_database.db"

# نقاط تجريبية فقط، لا تمثل أموالاً
PRIZES = [10, 20, 30, 50, 100, 200, 500, 1000]
WEIGHTS = [95, 2, 1, 1, 1, 0, 0, 0]

# =========================
# DATABASE
# =========================

def connect():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con


def init_db():
    con = connect()

    con.execute("""
    CREATE TABLE IF NOT EXISTS users (
        uid INTEGER PRIMARY KEY,
        username TEXT UNIQUE,
        password_hash TEXT,
        salt TEXT,
        balance INTEGER DEFAULT 0,
        created_at TEXT
    )
    """)

    con.execute("""
    CREATE TABLE IF NOT EXISTS history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        uid INTEGER,
        action TEXT,
        amount INTEGER,
        created_at TEXT
    )
    """)

    con.execute("""
    CREATE TABLE IF NOT EXISTS spins (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        uid INTEGER,
        prize INTEGER,
        created_at TEXT
    )
    """)

    con.commit()
    con.close()


def get_user(uid):
    con = connect()
    user = con.execute(
        "SELECT * FROM users WHERE uid=?", (uid,)
    ).fetchone()
    con.close()
    return user


def add_history(uid, action, amount):
    con = connect()
    con.execute("""
        INSERT INTO history(uid, action, amount, created_at)
        VALUES (?, ?, ?, ?)
    """, (uid, action, amount, datetime.now().isoformat()))
    con.commit()
    con.close()


init_db()


# =========================
# KEYBOARDS
# =========================

def main_menu():
    m = types.InlineKeyboardMarkup(row_width=2)

    m.add(
        types.InlineKeyboardButton(
            "👤 حسابي", callback_data="account"
        ),
        types.InlineKeyboardButton(
            "🆕 إنشاء حساب", callback_data="create"
        )
    )

    m.add(
        types.InlineKeyboardButton(
            "🎡 عجلة النقاط", callback_data="wheel"
        ),
        types.InlineKeyboardButton(
            "💰 رصيدي التجريبي", callback_data="balance"
        )
    )

    m.add(
        types.InlineKeyboardButton(
            "📜 سجل العمليات", callback_data="history"
        )
    )

    m.add(
        types.InlineKeyboardButton(
            "💬 الدعم الفني",
            url=f"https://t.me/{SUPPORT_USER}"
        )
    )

    return m


def back_menu():
    m = types.InlineKeyboardMarkup()
    m.add(types.InlineKeyboardButton(
        "🔙 القائمة الرئيسية", callback_data="main"
    ))
    return m


# =========================
# PASSWORD SECURITY
# =========================

def hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        bytes.fromhex(salt),
        200000
    ).hex()


# =========================
# START
# =========================

@bot.message_handler(commands=["start"])
def start(message):
    uid = message.from_user.id

    con = connect()
    con.execute("""
        INSERT OR IGNORE INTO users(uid, created_at)
        VALUES (?, ?)
    """, (uid, datetime.now().isoformat()))
    con.commit()
    con.close()

    bot.send_message(
        uid,
        "👋 أهلاً بك في البوت!\n\n"
        "اختر الخدمة التي تريدها:",
        reply_markup=main_menu()
    )


# =========================
# CALLBACKS
# =========================

@bot.callback_query_handler(func=lambda c: True)
def callbacks(call):

    uid = call.from_user.id
    data = call.data

    bot.answer_callback_query(call.id)

    if data == "main":
        bot.send_message(
            uid,
            "🏠 القائمة الرئيسية:",
            reply_markup=main_menu()
        )

    elif data == "account":
        user = get_user(uid)

        if not user["username"]:
            bot.send_message(
                uid,
                "❌ لم تنشئ حساباً بعد.",
                reply_markup=back_menu()
            )
            return

        bot.send_message(
            uid,
            f"👤 اسم المستخدم: {user['username']}\n"
            f"💰 النقاط التجريبية: {user['balance']}",
            reply_markup=back_menu()
        )

    elif data == "create":
        user = get_user(uid)

        if user["username"]:
            bot.send_message(
                uid,
                "⚠️ لديك حساب مسجل مسبقاً.",
                reply_markup=back_menu()
            )
            return

        msg = bot.send_message(
            uid,
            "✍️ أدخل اسم المستخدم الذي تريده.\n\n"
            "الشروط:\n"
            "• 6 أحرف أو أرقام على الأقل.\n"
            "• أحرف إنجليزية وأرقام فقط."
        )

        bot.register_next_step_handler(
            msg, process_username
        )

    elif data == "balance":
        user = get_user(uid)

        bot.send_message(
            uid,
            f"💰 رصيدك التجريبي: {user['balance']} نقطة",
            reply_markup=back_menu()
        )

    elif data == "history":
        con = connect()

        rows = con.execute("""
            SELECT action, amount, created_at
            FROM history
            WHERE uid=?
            ORDER BY id DESC LIMIT 10
        """, (uid,)).fetchall()

        con.close()

        if not rows:
            text = "📜 لا توجد عمليات مسجلة."
        else:
            text = "📜 آخر عملياتك:\n\n"

            for row in rows:
                text += (
                    f"• {row['action']}: "
                    f"{row['amount']} نقطة\n"
                )

        bot.send_message(
            uid, text, reply_markup=back_menu()
        )

    elif data == "wheel":
        user = get_user(uid)

        if not user["username"]:
            bot.send_message(
                uid,
                "أنشئ حسابك أولاً.",
                reply_markup=back_menu()
            )
            return

        m = types.InlineKeyboardMarkup()
        m.add(types.InlineKeyboardButton(
            "🎡 ابدأ تدوير العجلة",
            callback_data="spin"
        ))
        m.add(types.InlineKeyboardButton(
            "🔙 رجوع", callback_data="main"
        ))

        bot.send_message(
            uid,
            "🎡 عجلة النقاط التجريبية\n\n"
            "الجوائز: 10، 20، 30، 50، "
            "100، 200، 500، 1000 نقطة.\n\n"
            "احتمال 10 نقاط: 95%\n"
            "احتمال 1000 نقطة: 0%\n\n"
            "هذه نقاط تجريبية وليست أموالاً.",
            reply_markup=m
        )

    elif data == "spin":
        spin_wheel(uid)


# =========================
# CREATE ACCOUNT
# =========================

def process_username(message):

    uid = message.from_user.id
    username = message.text.strip()

    if not re.fullmatch(r"[a-zA-Z0-9]{6,32}", username):
        msg = bot.send_message(
            uid,
            "❌ الاسم غير صالح.\n"
            "يجب أن يحتوي على 6 أحرف أو أرقام على الأقل.\n"
            "حاول مرة ثانية:"
        )
        bot.register_next_step_handler(
            msg, process_username
        )
        return

    con = connect()

    exists = con.execute(
        "SELECT uid FROM users WHERE username=?",
        (username,)
    ).fetchone()

    con.close()

    if exists:
        msg = bot.send_message(
            uid,
            "❌ اسم المستخدم مستخدم مسبقاً.\n"
            "اختر اسماً آخر:"
        )
        bot.register_next_step_handler(
            msg, process_username
        )
        return

    msg = bot.send_message(
        uid,
        "✅ الاسم مقبول!\n\n"
        "🔐 أدخل كلمة المرور.\n"
        "يجب أن تتكون من 6 أحرف أو أرقام على الأقل.\n"
        "لا تستخدم كلمة مرور حساباتك الأخرى."
    )

    bot.register_next_step_handler(
        msg,
        lambda m: process_password(m, username)
    )


def process_password(message, username):

    uid = message.from_user.id
    password = message.text.strip()

    if not re.fullmatch(r"[a-zA-Z0-9]{6,64}", password):
        msg = bot.send_message(
            uid,
            "❌ كلمة المرور غير صالحة.\n"
            "أدخل 6 أحرف أو أرقام على الأقل:"
        )
        bot.register_next_step_handler(
            msg,
            lambda m: process_password(m, username)
        )
        return

    salt = secrets.token_hex(16)
    password_hash = hash_password(password, salt)

    con = connect()

    try:
        con.execute("""
            UPDATE users
            SET username=?, password_hash=?, salt=?
            WHERE uid=?
        """, (username, password_hash, salt, uid))

        con.commit()

    except sqlite3.IntegrityError:
        bot.send_message(uid, "❌ الاسم مستخدم مسبقاً.")
        con.close()
        return

    con.close()

    try:
        bot.delete_message(
            message.chat.id,
            message.message_id
        )
    except Exception:
        pass

    bot.send_message(
        uid,
        "🎉 تم إنشاء حسابك بنجاح!\n\n"
        f"👤 اسم المستخدم: {username}\n"
        "🔐 تم حفظ كلمة المرور بشكل مشفر.\n\n"
        "احتفظ بكلمة المرور ولا تشاركها.",
        reply_markup=main_menu()
    )

    bot.send_message(
        ADMIN_ID,
        f"🆕 تسجيل حساب جديد\n"
        f"Telegram ID: {uid}\n"
        f"Username: {username}"
    )


# =========================
# WHEEL
# =========================

def spin_wheel(uid):

    user = get_user(uid)

    if not user or not user["username"]:
        bot.send_message(
            uid, "❌ أنشئ حسابك أولاً."
        )
        return

    prize = random.choices(
        PRIZES,
        weights=WEIGHTS,
        k=1
    )[0]

    con = connect()

    con.execute("""
        UPDATE users
        SET balance = balance + ?
        WHERE uid=?
    """, (prize, uid))

    con.execute("""
        INSERT INTO spins(uid, prize, created_at)
        VALUES (?, ?, ?)
    """, (uid, prize, datetime.now().isoformat()))

    con.commit()
    con.close()

    add_history(
        uid,
        "جائزة عجلة تجريبية",
        prize
    )

    bot.send_message(
        uid,
        "🎉 انتهت الجولة!\n\n"
        f"🏆 جائزتك: {prize} نقطة تجريبية\n"
        f"💰 رصيدك الجديد: {user['balance'] + prize}",
        reply_markup=main_menu()
    )


# =========================
# ADMIN
# =========================

@bot.message_handler(commands=["credit"])
def admin_credit(message):

    if message.from_user.id != ADMIN_ID:
        return

    try:
        parts = message.text.split()

        target = int(parts[1])
        amount = int(parts[2])

        if amount <= 0 or amount > 1000000:
            raise ValueError

    except (IndexError, ValueError):
        bot.reply_to(
            message,
            "الاستخدام:\n/credit USER_ID AMOUNT"
        )
        return

    con = connect()

    result = con.execute(
        "UPDATE users SET balance=balance+? WHERE uid=?",
        (amount, target)
    )

    con.commit()
    changed = result.rowcount
    con.close()

    if not changed:
        bot.reply_to(message, "❌ المستخدم غير موجود.")
        return

    add_history(
        target,
        "إضافة نقاط إدارية تجريبية",
        amount
    )

    bot.reply_to(
        message,
        f"✅ تمت إضافة {amount} نقطة تجريبية."
    )

    bot.send_message(
        target,
        f"🎁 تمت إضافة {amount} نقطة تجريبية إلى حسابك."
    )


# =========================
# RUN
# =========================

print("Bot is running...")
bot.infinity_polling(
    skip_pending=True,
    timeout=30,
    long_polling_timeout=30
)

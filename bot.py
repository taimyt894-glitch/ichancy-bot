import telebot
from telebot import types
import json
import time
import os
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler

# خادم ويب لإبقاء البوت نشطاً 24 ساعة على Render
class KeepAlive(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Ichancy Bot is Live 24/7")

def run_web():
    port = int(os.environ.get("PORT", 8080))
    HTTPServer(("0.0.0.0", port), KeepAlive).serve_forever()

threading.Thread(target=run_web, daemon=True).start()

# إعدادات البوت
API_TOKEN = '9169988926:AAHGhjH_JysN34Kfx1dTcExRP6uu_JPF6rs'
ADMIN_ID = 7433018409
SUPPORT_USER = 'taimyt894'
SYRIATEL_CASH = '0933538307'
SHAM_CASH_ACCOUNT = 'de4bff6407715b1bc3b165268dca0d61'
SHAM_CASH_NAME = 'تيم فراس سلوم'
SITE_URL = 'https://ichancy.com'

# ضع رابط عجلة الحظ (Netlify) هنا إذا أردتها تطبيقاً، أو اتركه ليعمل كزر مباشر
WHEEL_WEBAPP_URL = 'https://netlify.app'
SPIN_COOLDOWN = 86400

bot = telebot.TeleBot(API_TOKEN)
users_data = {}

# تفعيل الزر الأزرق بجانب مربع الكتابة
bot.set_my_commands([
    types.BotCommand("start", "تشغيل البوت والقائمة الرئيسية"),
    types.BotCommand("balance", "عرض رصيدي الحالي")
])
bot.set_chat_menu_button(menu_button=types.MenuButtonCommands(type="commands"))

def get_user(uid):
    if uid not in users_data:
        users_data[uid] = {'balance': 0, 'ichancy_user': None, 'referrals': 0, 'history': [], 'last_spin': 0}
    return users_data[uid]

def main_inline_menu():
    m = types.InlineKeyboardMarkup(row_width=2)
    m.add(types.InlineKeyboardButton("⚡ معلومات الحساب", callback_data="account_info"))
    m.add(types.InlineKeyboardButton("✳️ جميع العروض", callback_data="offers"))
    m.add(
        types.InlineKeyboardButton("📥 شحن محفظة البوت", callback_data="deposit_bot"),
        types.InlineKeyboardButton("📤 السحب من محفظة البوت", callback_data="withdraw_bot")
    )
    m.add(
        types.InlineKeyboardButton("⬇️ سحب من ichancy", callback_data="withdraw_ichancy"),
        types.InlineKeyboardButton("⬆️ شحن حساب ichancy", callback_data="deposit_ichancy")
    )
    m.add(types.InlineKeyboardButton("😱 التعبئة بالدين", callback_data="loan"))
    m.add(types.InlineKeyboardButton("💸 الكاشباك", callback_data="cashback"))
    m.add(types.InlineKeyboardButton("🥳 اليانصيب الاسبوعي", callback_data="lottery"))
    m.add(types.InlineKeyboardButton("🔥 شارك إصابتك", callback_data="share_win"))
    m.add(types.InlineKeyboardButton("🎁 كود هدية", callback_data="gift_code"))
    m.add(
        types.InlineKeyboardButton("📜 عرض السجل المالي", callback_data="history"),
        types.InlineKeyboardButton("👥 الإحالات", callback_data="referrals")
    )
    m.add(types.InlineKeyboardButton("🗑️ حذف الحساب", callback_data="delete_account"))
    m.add(types.InlineKeyboardButton("🌐 الذهاب للموقع", url=SITE_URL))
    m.add(types.InlineKeyboardButton("💬 مراسلة الدعم", url=f"https://t.me{SUPPORT_USER}"))
    m.add(types.InlineKeyboardButton("💸 استرداد آخر طلب سحب", callback_data="refund_withdraw"))
    m.add(types.InlineKeyboardButton("🎡 تدوير العجلة", web_app=types.WebAppInfo(url=WHEEL_WEBAPP_URL)))
    m.add(types.InlineKeyboardButton("📜 دليل المستخدم وشروط البوت", callback_data="terms"))
    return m

def back_button():
    m = types.InlineKeyboardMarkup()
    m.add(types.InlineKeyboardButton("🔙 العودة للقائمة الرئيسية", callback_data="main_menu"))
    return m
@bot.message_handler(commands=['start'])
def send_welcome(message):
    uid = message.from_user.id
    get_user(uid)
    args = message.text.split()
    if len(args) > 1 and args[1].isdigit():
        ref_id = int(args[1])
        if ref_id != uid and ref_id in users_data:
            users_data[ref_id]['referrals'] += 1
            try:
                bot.send_message(ref_id, f"🎉 مبروك! لديك إحالة جديدة (L1)\n🆔 معرف المستخدم: `{uid}`", parse_mode="Markdown")
            except:
                pass
    
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add(types.KeyboardButton("🎡 افتح عجلة الحظ", web_app=types.WebAppInfo(url=WHEEL_WEBAPP_URL)))
    bot.send_message(message.chat.id, "👋 أهلاً بك في البوت الرسمي لـ Ichancy!", reply_markup=kb)
    bot.send_message(message.chat.id, "اختر إحدى الخدمات أدناه:", reply_markup=main_inline_menu())

@bot.message_handler(commands=['balance'])
def send_balance_cmd(message):
    user = get_user(message.from_user.id)
    bot.send_message(message.chat.id, f"💰 **رصيد محفظتك الحالي:** `{user['balance']} ل.س`", reply_markup=back_button(), parse_mode="Markdown")

@bot.message_handler(content_types=['web_app_data'])
def handle_webapp_spin(message):
    uid = message.from_user.id
    user = get_user(uid)
    current_time = time.time()
    
    if current_time - user.get('last_spin', 0) < SPIN_COOLDOWN:
        rem = int(SPIN_COOLDOWN - (current_time - user['last_spin']))
        bot.send_message(message.chat.id, f"⏳ انتظر {rem // 3600} ساعة و {(rem % 3600) // 60} دقيقة للمحاولة مرة أخرى.")
        return

    try:
        data = json.loads(message.web_app_data.data)
        won = int(data.get('prize', 0))
        user['last_spin'] = current_time
        if won > 0:
            user['balance'] += won
            user['history'].append(f"🎡 عجلة الحظ: +{won} ل.س")
            bot.send_message(message.chat.id, f"🎉 تهانينا! تم إضافة مبلغ **{won}** ليرة سورية جديدة إلى رصيدك في البوت.", parse_mode="Markdown")
        else:
            bot.send_message(message.chat.id, "😔 حظ أوفر في المرة القادمة! حصلت على 0 ليرة سورية.")
    except:
        pass

@bot.callback_query_handler(func=lambda call: True)
def handle_callbacks(call):
    uid = call.from_user.id
    user = get_user(uid)
    data = call.data

    if data == "main_menu":
        bot.edit_message_text("اختر إحدى الخدمات أدناه:", call.message.chat.id, call.message.message_id, reply_markup=main_inline_menu())
    elif data == "account_info":
        acc = user['ichancy_user'] or "غير مسجل بعد"
        text = f"⚡ **معلومات حسابك:**\n\n🆔 معرف التليجرام: `{uid}`\n👤 حساب Ichancy: `{acc}`\n💰 رصيد محفظة البوت: **{user['balance']} ل.س**"
        m = types.InlineKeyboardMarkup()
        if not user['ichancy_user']:
            m.add(types.InlineKeyboardButton("🆕 إنشاء حساب Ichancy الآن", callback_data="create_acc"))
        m.add(types.InlineKeyboardButton("🔙 العودة للقائمة الرئيسية", callback_data="main_menu"))
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id, reply_markup=m, parse_mode="Markdown")
    elif data == "create_acc":
        msg = bot.send_message(call.message.chat.id, "✍️ أرسل اسم المستخدم (Username) بالإنجليزية:")
        bot.register_next_step_handler(msg, process_create_account)
    elif data == "deposit_bot":
        text = f"📥 **شحن محفظة البوت:**\n\n🔸 **سيريتل كاش:** `{SYRIATEL_CASH}`\n🔹 **شام كاش:** `{SHAM_CASH_ACCOUNT}` ({SHAM_CASH_NAME})\n\nأرسل **طريقة الدفع + رقم العملية + المبلغ**:"
        msg = bot.send_message(call.message.chat.id, text, parse_mode="Markdown")
        bot.register_next_step_handler(msg, process_deposit_bot)
    elif data == "withdraw_bot":
        msg = bot.send_message(call.message.chat.id, "📤 أرسل **المبلغ + طريقة الاستلام + الرقم**:", parse_mode="Markdown")
        bot.register_next_step_handler(msg, process_withdraw_bot)
    elif data == "deposit_ichancy":
        if not user['ichancy_user']:
            bot.answer_callback_query(call.id, "⚠️ أنشئ حساب Ichancy أولاً!", show_alert=True)
            return
        msg = bot.send_message(call.message.chat.id, f"⬆️ رصيدك: {user['balance']} ل.س\nأرسل المبلغ المطلوب تحويله:")
        bot.register_next_step_handler(msg, process_transfer_to_ichancy)
    elif data == "referrals":
        ref_link = f"https://t.me{bot.get_me().username}?start={uid}"
        bot.edit_message_text(f"👥 عدد إحالاتك: **{user['referrals']}**\nرابط الدعوة:\n`{ref_link}`", call.message.chat.id, call.message.message_id, reply_markup=back_button(), parse_mode="Markdown")
    elif data == "gift_code":
        msg = bot.send_message(call.message.chat.id, "🎁 أدخل كود الهدية:")
        bot.register_next_step_handler(msg, process_gift_code)
    elif data == "history":
        hist = "\n".join(user['history'][-5:]) if user['history'] else "لا توجد عمليات بعد."
        bot.edit_message_text(f"📜 **آخر 5 عمليات:**\n\n{hist}", call.message.chat.id, call.message.message_id, reply_markup=back_button(), parse_mode="Markdown")
    elif data == "terms":
        bot.edit_message_text("📜 **شروط البوت:**\n1. الشحن عبر سيريتل كاش وشام كاش.\n2. التنفيذ خلال دقائق.", call.message.chat.id, call.message.message_id, reply_markup=back_button(), parse_mode="Markdown")
    elif data.startswith("approve_") and uid == ADMIN_ID:
        _, tid, amt = data.split("_")
        tuser = get_user(int(tid))
        tuser['balance'] += int(amt)
        tuser['history'].append(f"✅ شحن: +{amt} ل.س")
        bot.send_message(int(tid), f"✅ تم إضافة **{amt} ل.س** إلى محفظتك!", parse_mode="Markdown")
        bot.edit_message_text(f"تم شحن {amt} للمستخدم {tid} ✔️", call.message.chat.id, call.message.message_id)
    else:
        bot.answer_callback_query(call.id, "⏳ هذه الميزة قيد التفعيل حالياً!", show_alert=True)

def process_create_account(message):
    user = get_user(message.from_user.id)
    user['ichancy_user'] = message.text.strip()
    bot.send_message(message.chat.id, f"✅ تم إنشاء حسابك: `{user['ichancy_user']}`\n🔑 كلمة المرور: `123456`", reply_markup=back_button(), parse_mode="Markdown")

def process_deposit_bot(message):
    uid = message.from_user.id
    bot.send_message(message.chat.id, "⏳ تم إرسال طلب الشحن للإدارة.", reply_markup=back_button())
    m = types.InlineKeyboardMarkup(row_width=3)
    m.add(types.InlineKeyboardButton("✅ +10,000", callback_data=f"approve_{uid}_10000"), types.InlineKeyboardButton("✅ +50,000", callback_data=f"approve_{uid}_50000"), types.InlineKeyboardButton("✅ +100,000", callback_data=f"approve_{uid}_100000"))
    bot.send_message(ADMIN_ID, f"📥 **طلب شحن:** من `{uid}`\n{message.text}", reply_markup=m, parse_mode="Markdown")

def process_withdraw_bot(message):
    bot.send_message(message.chat.id, "⏳ تم استلام طلب السحب.", reply_markup=back_button())
    bot.send_message(ADMIN_ID, f"📤 **طلب سحب:** من `{message.from_user.id}`\n{message.text}", parse_mode="Markdown")

def process_transfer_to_ichancy(message):
    user = get_user(message.from_user.id)
    if not message.text.isdigit() or int(message.text) > user['balance'] or int(message.text) <= 0:
        bot.send_message(message.chat.id, "❌ مبلغ غير صحيح أو رصيد غير كافٍ.", reply_markup=back_button())
        return
    amt = int(message.text)
    user['balance'] -= amt
    user['history'].append(f"⬆️ شحن Ichancy: -{amt} ل.س")
    bot.send_message(message.chat.id, f"✅ تم خصم {amt} ل.س وجاري شحن `{user['ichancy_user']}`.", reply_markup=back_button(), parse_mode="Markdown")
    bot.send_message(ADMIN_ID, f"⬆️ **شحن Ichancy:** `{user['ichancy_user']}` بمبلغ `{amt}`", parse_mode="Markdown")

def process_gift_code(message):
    if message.text.strip() == "VIP2026":
        get_user(message.from_user.id)['balance'] += 5000
        bot.send_message(message.chat.id, "🎉 مبروك! حصلت على 5,000 ل.س هدية!", reply_markup=back_button())
    else:
        bot.send_message(message.chat.id, "❌ كود غير صحيح.", reply_markup=back_button())

print("البوت يعمل الآن بنجاح...")
bot.infinity_polling()

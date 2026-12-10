import telebot
from telebot import types

API_TOKEN = '9169988926:AAHGhjH_JysN34Kfx1dTcExRP6uu_JPF6rs'
ADMIN_ID = 7433018409
SUPPORT_USER = 'taimyt894'
SYRIATEL_CASH = '0933538307'
SHAM_CASH_ACCOUNT = 'de4bff6407715b1bc3b165268dca0d61'
SHAM_CASH_NAME = 'تيم فراس سلوم'
SITE_URL = 'https://ichancy.com'

bot = telebot.TeleBot(API_TOKEN)
users_data = {}

def get_user(uid):
    if uid not in users_data:
        users_data[uid] = {'balance': 0, 'ichancy_user': None, 'referrals': 0, 'history': []}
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
    m.add(types.InlineKeyboardButton("🎡 تدوير العجلة", callback_data="spin_wheel"))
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
    bot.send_message(message.chat.id, "👋 أهلاً بك في البوت الرسمي لـ Ichancy!\n\nاختر إحدى الخدمات أدناه:", reply_markup=main_inline_menu())

@bot.callback_query_handler(func=lambda call: True)
def handle_callbacks(call):
    uid = call.from_user.id
    user = get_user(uid)
    data = call.data

    if data == "main_menu":
        bot.edit_message_text("👋 أهلاً بك في البوت الرسمي لـ Ichancy!\n\nاختر إحدى الخدمات أدناه:", call.message.chat.id, call.message.message_id, reply_markup=main_inline_menu())

    elif data == "account_info":
        acc = user['ichancy_user'] or "غير مسجل بعد"
        text = f"⚡ **معلومات حسابك:**\n\n🆔 معرف التليجرام: `{uid}`\n👤 حساب Ichancy: `{acc}`\n💰 رصيد محفظة البوت: **{user['balance']} ل.س**"
        m = types.InlineKeyboardMarkup()
        if not user['ichancy_user']:
            m.add(types.InlineKeyboardButton("🆕 إنشاء حساب Ichancy الآن", callback_data="create_acc"))
        m.add(types.InlineKeyboardButton("🔙 العودة للقائمة الرئيسية", callback_data="main_menu"))
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id, reply_markup=m, parse_mode="Markdown")

    elif data == "create_acc":
        msg = bot.send_message(call.message.chat.id, "✍️ أرسل اسم المستخدم (Username) الذي تريده لحسابك بالإنجليزية:")
        bot.register_next_step_handler(msg, process_create_account)

    elif data == "deposit_bot":
        text = (
            "📥 **شحن محفظة البوت:**\n\n"
            f"🔸 **سيريتل كاش:** `{SYRIATEL_CASH}`\n\n"
            f"🔹 **شام كاش (Sham Cash):**\n• المحفظة: `{SHAM_CASH_ACCOUNT}`\n• الاسم: **{SHAM_CASH_NAME}**\n\n"
            "بعد التحويل، أرسل **طريقة الدفع + رقم العملية + المبلغ** هنا:"
        )
        msg = bot.send_message(call.message.chat.id, text, parse_mode="Markdown")
        bot.register_next_step_handler(msg, process_deposit_bot)

    elif data == "withdraw_bot":
        msg = bot.send_message(call.message.chat.id, "📤 أرسل **المبلغ المطلوب سحبه + طريقة الاستلام + الرقم**:", parse_mode="Markdown")
        bot.register_next_step_handler(msg, process_withdraw_bot)

    elif data == "deposit_ichancy":
        if not user['ichancy_user']:
            bot.answer_callback_query(call.id, "⚠️ يجب إنشاء حساب Ichancy أولاً من معلومات الحساب!", show_alert=True)
            return
        msg = bot.send_message(call.message.chat.id, f"⬆️ رصيد محفظتك: {user['balance']} ل.س\nأرسل المبلغ المطلوب تحويله لحسابك `{user['ichancy_user']}`:", parse_mode="Markdown")
        bot.register_next_step_handler(msg, process_transfer_to_ichancy)

    elif data == "referrals":
        ref_link = f"https://t.me{bot.get_me().username}?start={uid}"
        text = f"👥 **نظام الإحالات:**\n\nعدد إحالاتك: **{user['referrals']}**\nرابط الدعوة:\n`{ref_link}`"
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id, reply_markup=back_button(), parse_mode="Markdown")

    elif data == "gift_code":
        msg = bot.send_message(call.message.chat.id, "🎁 أدخل كود الهدية الآن:")
        bot.register_next_step_handler(msg, process_gift_code)

    elif data == "history":
        hist = "\n".join(user['history'][-5:]) if user['history'] else "لا توجد عمليات مسجلة بعد."
        bot.edit_message_text(f"📜 **آخر 5 عمليات:**\n\n{hist}", call.message.chat.id, call.message.message_id, reply_markup=back_button(), parse_mode="Markdown")

    elif data == "terms":
        text = "📜 **دليل المستخدم وشروط البوت:**\n\n1. الشحن متاح عبر سيريتل كاش وشام كاش.\n2. يتم تنفيذ الطلبات خلال دقائق."
        bot.edit_message_text(text, call.message.chat.id, call.message.message_id, reply_markup=back_button(), parse_mode="Markdown")

    elif data.startswith("approve_"):
        if uid != ADMIN_ID:
            return
        _, tid, amt = data.split("_")
        tid, amt = int(tid), int(amt)
        tuser = get_user(tid)
        tuser['balance'] += amt
        tuser['history'].append(f"✅ شحن محفظة: +{amt} ل.س")
        bot.send_message(tid, f"✅ تم تأكيد عملية الشحن وإضافة **{amt} ل.س** إلى محفظتك!", parse_mode="Markdown")
        bot.edit_message_text(f"تمت الموافقة على شحن {amt} للمستخدم {tid} ✔️", call.message.chat.id, call.message.message_id)

    else:
        bot.answer_callback_query(call.id, "⏳ هذه الميزة قيد التفعيل حالياً!", show_alert=True)

def process_create_account(message):
    uid = message.from_user.id
    user = get_user(uid)
    uname = message.text.strip()
    user['ichancy_user'] = uname
    bot.send_message(message.chat.id, f"✅ تم إنشاء حسابك!\n👤 الاسم: `{uname}`\n🔑 كلمة المرور: `123456`", reply_markup=back_button(), parse_mode="Markdown")
    bot.send_message(ADMIN_ID, f"🆕 **حساب جديد:**\nالمستخدم: `{uid}`\nالاسم: `{uname}`", parse_mode="Markdown")

def process_deposit_bot(message):
    uid = message.from_user.id
    bot.send_message(message.chat.id, "⏳ تم إرسال طلب الشحن للإدارة، سيصلك إشعار فور التأكيد.", reply_markup=back_button())
    m = types.InlineKeyboardMarkup(row_width=3)
    m.add(
        types.InlineKeyboardButton("✅ +10,000", callback_data=f"approve_{uid}_10000"),
        types.InlineKeyboardButton("✅ +50,000", callback_data=f"approve_{uid}_50000"),
        types.InlineKeyboardButton("✅ +100,000", callback_data=f"approve_{uid}_100000")
    )
    bot.send_message(ADMIN_ID, f"📥 **طلب شحن محفظة:**\nمن: `{uid}`\nالتفاصيل: {message.text}", reply_markup=m, parse_mode="Markdown")

def process_withdraw_bot(message):
    uid = message.from_user.id
    bot.send_message(message.chat.id, "⏳ تم استلام طلب السحب وجاري المعالجة.", reply_markup=back_button())
    bot.send_message(ADMIN_ID, f"📤 **طلب سحب:**\nمن: `{uid}`\nالتفاصيل: {message.text}", parse_mode="Markdown")

def process_transfer_to_ichancy(message):
    uid = message.from_user.id
    user = get_user(uid)
    if not message.text.isdigit():
        bot.send_message(message.chat.id, "❌ يرجى إدخال رقم صحيح.", reply_markup=back_button())
        return
    amt = int(message.text)
    if amt > user['balance'] or amt <= 0:
        bot.send_message(message.chat.id, "❌ رصيد محفظتك غير كافٍ!", reply_markup=back_button())
        return
    user['balance'] -= amt
    user['history'].append(f"⬆️ شحن Ichancy: -{amt} ل.س")
    bot.send_message(message.chat.id, f"✅ تم خصم {amt} ل.س وجاري شحن حسابك `{user['ichancy_user']}`!", reply_markup=back_button(), parse_mode="Markdown")
    bot.send_message(ADMIN_ID, f"⬆️ **شحن Ichancy:**\nالحساب: `{user['ichancy_user']}`\nالمبلغ: `{amt}`", parse_mode="Markdown")

def process_gift_code(message):
    if message.text.strip() == "VIP2026":
        user = get_user(message.from_user.id)
        user['balance'] += 5000
        bot.send_message(message.chat.id, "🎉 مبروك! حصلت على 5,000 ل.س هدية!", reply_markup=back_button())
    else:
        bot.send_message(message.chat.id, "❌ كود الهدية غير صحيح.", reply_markup=back_button())

print("البوت يعمل الآن بنجاح...")
bot.infinity_polling()

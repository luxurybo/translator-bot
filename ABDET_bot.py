import telebot
from telebot import types
from deep_translator import GoogleTranslator
import os

# بيانات البوت
TOKEN = '8415383310:AAEcNvz79IuHfJNwyuS5TtrN3Z-hXUBbWl4'
CHANNEL_USER = '@luxuuuuuury'
DEV_USER = '@x_luxury_1'
ADMIN_ID = 7789885440  # آيدي حسابك الخاص لتلقي الإشعارات

bot = telebot.TeleBot(TOKEN)
user_data = {}

# قائمة اللغات
LANGS = {
    'العربية 🇸🇦': 'ar', 'English 🇺🇸': 'en', 'Français 🇫🇷': 'fr',
    'Türkçe 🇹🇷': 'tr', 'Deutsch 🇩🇪': 'de', 'Español 🇪🇸': 'es',
    'Italiano 🇮🇹': 'it', 'Русский 🇷🇺': 'ru', '中文 🇨🇳': 'zh-CN', '日本語 🇯🇵': 'ja'
}

# دالة لحفظ المستخدمين الجدد
def save_user(user_id):
    if not os.path.exists("users.txt"):
        open("users.txt", "w").close()
    with open("users.txt", "r+") as f:
        users = f.read().splitlines()
        if str(user_id) not in users:
            f.write(str(user_id) + "\n")
            return True
    return False

def is_sub(uid):
    try:
        s = bot.get_chat_member(CHANNEL_USER, uid).status
        return s in ['creator', 'administrator', 'member']
    except: return True

def show_src_menu(message, is_edit=False):
    user_data[message.chat.id] = {'src': 'auto', 'dest': 'ar'}
    markup = types.InlineKeyboardMarkup(row_width=2)
    btns = [types.InlineKeyboardButton(text=n, callback_data=f"src_{c}") for n, c in LANGS.items()]
    markup.add(types.InlineKeyboardButton("✨ تلقائي (Auto Detect)", callback_data="src_auto"))
    markup.add(*btns)
    
    text = "🌐 الخطوة 1: اختر لغة النص الذي ستكتبه:"
    if is_edit:
        bot.edit_message_text(text, message.chat.id, message.id, reply_markup=markup)
    else:
        bot.send_message(message.chat.id, text, reply_markup=markup)

@bot.message_handler(commands=['start'])
def start(m):
    # حفظ المستخدم وإرسال إشعار لك
    is_new = save_user(m.chat.id)
    if is_new:
        user_info = f"🔔 مستخدم جديد دخل للبوت!\n\n👤 الاسم: {m.from_user.first_name}\n🆔 الآيدي: {m.chat.id}\n🔗 اليوزر: @{m.from_user.username if m.from_user.username else 'لا يوجد'}"
        try:
            bot.send_message(ADMIN_ID, user_info)
        except:
            pass

    name = m.from_user.first_name
    welcome_markup = types.InlineKeyboardMarkup(row_width=2)
    btn_ch = types.InlineKeyboardButton("📢 قناة البوت", url=f"https://t.me/{CHANNEL_USER[1:]}")
    btn_dev = types.InlineKeyboardButton("👨‍💻 المطور", url=f"https://t.me/{DEV_USER[1:]}")
    welcome_markup.add(btn_ch, btn_dev)

    welcome_text = (
        f"مرحباً ({name}) في ABDET BOT للترجمة 🌐\n\n"
        "📱 ابدأ الآن:\n"
        f"📢 قناة البوت: {CHANNEL_USER}\n"
        f"👨‍💻 المطور: {DEV_USER}\n"
        "إذا واجهتك مشكلة راسلني أو إذا عندك أفكار لأضيفها فالبوت راسلني 🫱🏽‍🫲🏻😁\n\n"
        "📌 ترجمة النصوص الفورية"
    )
    bot.send_message(m.chat.id, welcome_text, reply_markup=welcome_markup)
    show_src_menu(m)

@bot.message_handler(commands=['stats'])
def stats(m):
    if m.chat.id == ADMIN_ID:
        if os.path.exists("users.txt"):
            with open("users.txt", "r") as f:
                count = len(f.read().splitlines())
            bot.reply_to(m, f"📊 إحصائيات البوت:\n\n👥 عدد المشتركين الكلي: {count}")
        else:
            bot.reply_to(m, "📊 لا يوجد مشتركين بعد.")

@bot.callback_query_handler(func=lambda c: c.data == 'go_back')
def go_back(c):
    show_src_menu(c.message, is_edit=True)

@bot.callback_query_handler(func=lambda c: c.data.startswith('src_'))
def set_src(c):
    user_data[c.message.chat.id]['src'] = c.data.replace('src_', '')
    markup = types.InlineKeyboardMarkup(row_width=2)
    btns = [types.InlineKeyboardButton(text=n, callback_data=f"dest_{c}") for n, c in LANGS.items()]
    markup.add(*btns)
    markup.add(types.InlineKeyboardButton("🔙 العودة للخلف", callback_data="go_back"))
    bot.edit_message_text("🎯 الخطوة 2: اختر اللغة التي تريد الترجمة إليها:", c.message.chat.id, c.message.id, reply_markup=markup)

@bot.callback_query_handler(func=lambda c: c.data.startswith('dest_'))
def set_dest(c):
    dest_code = c.data.replace('dest_', '')
    user_data[c.message.chat.id]['dest'] = dest_code
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("🔄 إعادة ضبط اللغات", callback_data="go_back"))
    bot.edit_message_text(f"✅ تم الإعداد بنجاح\nسأترجم الآن إلى ({dest_code})\n\n🚀 أرسل نصك الآن ليتم ترجمته فوراً!", c.message.chat.id, c.message.id, reply_markup=markup)

@bot.message_handler(func=lambda m: True)
def do_trans(m):
    if not is_sub(m.from_user.id):
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton("✅ اشترك هنا", url=f"https://t.me/{CHANNEL_USER[1:]}"))
        return bot.reply_to(m, "⚠️ عذراً، يجب عليك الاشتراك في القناة أولاً لاستخدام البوت:", reply_markup=markup)
    
    cfg = user_data.get(m.chat.id, {'src': 'auto', 'dest': 'ar'})
    try:
        res = GoogleTranslator(source=cfg['src'], target=cfg['dest']).translate(m.text)
        bot.reply_to(m, f"💡 الترجمة الجاهزة:\n\n{res}\n\n✨ شكراً لاستخدامك ABDET BOT")
    except:
        bot.reply_to(m, "❌ فشلت الترجمة، حاول مرة أخرى لاحقاً.")

print("🚀 البوت يعمل الآن.. الإشعارات ستصلك يا عبدو!")
bot.infinity_polling()

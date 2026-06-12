import telebot
import random
import json
import os
from datetime import datetime

# ================== YEH BADLEVEIN ==================
TOKEN = "8685159157:AAEOtz9rDOzDqHIfKDMKJew2iq8LOqUjo9E"

# Tera YouTube channel link
CHANNEL_LINK = "https://youtube.com/@gfx_ankit?feature=shared"

# Tera Telegram username credit ke liye
CREDIT_NAME = "@gfx_ankit"

# Redeem codes list - Inhe add kar (Codes: Amount format)
# Example: "CODE100:100" means CODE100 = ₹100
REDEEM_CODES = {
    "GOLD50": 50,
    "GOLD100": 100,
    "GOLD200": 200,
    "GOLD500": 500,
    "SILVER25": 25,
    "SILVER75": 75,
    "BONUS10": 10,
    "LUCKY100": 100,
    "SUPER200": 200,
    "MEGA500": 500
}
# ==================================================

# Data file
DATA_FILE = "subscribers.json"

bot = telebot.TeleBot(TOKEN)

# Load/Save data
def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {}

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

# Load used codes
USED_CODES_FILE = "used_codes.json"

def load_used_codes():
    if os.path.exists(USED_CODES_FILE):
        with open(USED_CODES_FILE, "r") as f:
            return json.load(f)
    return []

def save_used_codes(codes):
    with open(USED_CODES_FILE, "w") as f:
        json.dump(codes, f, indent=2)

# ==================== BUTTONS ====================

def main_keyboard():
    keyboard = telebot.types.InlineKeyboardMarkup()
    keyboard.add(telebot.types.InlineKeyboardButton("📺 Subscribe & Get Reward", url=CHANNEL_LINK))
    keyboard.add(telebot.types.InlineKeyboardButton("✅ I Subscribed", callback_data="check_sub"))
    keyboard.add(telebot.types.InlineKeyboardButton("🎁 My Rewards", callback_data="my_rewards"))
    return keyboard

def back_keyboard():
    keyboard = telebot.types.InlineKeyboardMarkup()
    keyboard.add(telebot.types.InlineKeyboardButton("🔙 Back", callback_data="back"))
    return keyboard

# ==================== START ====================

@bot.message_handler(commands=['start'])
def send_welcome(message):
    user_id = str(message.from_user.id)
    data = load_data()
    
    welcome_text = f"""
🎉 WELCOME TO REWARD BOT! 🎉

📺 Subscribe to my YouTube channel:
{CHANNEL_LINK}

✅ After subscribing, click "I Subscribed" button
🎁 Get FREE redeem codes worth ₹50 to ₹500!

📝 Rules:
- One reward per person only
- Use code before expiration
- Credit: {CREDIT_NAME}

Let's go! 👇
"""
    bot.reply_to(message, welcome_text, reply_markup=main_keyboard())

# ==================== CALLBACKS ====================

@bot.callback_query_handler(func=lambda call: True)
def handle_callback(call):
    user_id = str(call.from_user.id)
    data = load_data()
    
    if call.data == "check_sub":
        # Check if already claimed
        if user_id in data and data[user_id].get("reward_claimed"):
            bot.answer_callback_query(call.id, "❌ You already claimed your reward!", show_alert=True)
            return
        
        # Give reward
        available_codes = list(REDEEM_CODES.keys())
        
        if not available_codes:
            bot.answer_callback_query(call.id, "❌ Sorry! All rewards claimed!", show_alert=True)
            return
        
        # Random code choose kar
        code = random.choice(available_codes)
        amount = REDEEM_CODES[code]
        
        # Save user data
        if user_id not in data:
            data[user_id] = {}
        
        data[user_id] = {
            "reward_claimed": True,
            "code": code,
            "amount": amount,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M")
        }
        save_data(data)
        
        # Mark code as used
        used_codes = load_used_codes()
        used_codes.append({
            "code": code,
            "user_id": user_id,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M")
        })
        save_used_codes(used_codes)
        
        reward_text = f"""
🎉 CONGRATULATIONS! 🎉

✅ You subscribed successfully!

🎁 YOUR REWARD:
╔══════════════════════╗
║  CODE: {code}        ║
║  VALUE: ₹{amount}          ║
╚══════════════════════╝

📝 How to use:
1. Go to the website where code is valid
2. Enter this code
3. Enjoy your reward!

⚠️ Note: This code can be used only ONCE!

Credit: {CREDIT_NAME}
"""
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text=reward_text,
            reply_markup=back_keyboard()
        )
        bot.answer_callback_query(call.id, "🎉 Reward claimed!", show_alert=True)
    
    elif call.data == "my_rewards":
        if user_id in data and data[user_id].get("reward_claimed"):
            user_data = data[user_id]
            bot.edit_message_text(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                text=f"""
🎁 YOUR REWARDS:

✅ CODE: {user_data['code']}
💰 VALUE: ₹{user_data['amount']}
📅 Date: {user_data['date']}

Status: UNUSED

Credit: {CREDIT_NAME}
""",
                reply_markup=back_keyboard()
            )
        else:
            bot.answer_callback_query(call.id, "❌ You haven't subscribed yet!", show_alert=True)
    
    elif call.data == "back":
        bot.edit_message_text(
            chat_id=call.message.chat.id,
            message_id=call.message.message_id,
            text="""
🎉 REWARD BOT! 🎉

📺 Subscribe & Get FREE redeem codes!

📝 Rules:
- One reward per person only
- Click "I Subscribed" after subscribing
""",
            reply_markup=main_keyboard()
        )

# ==================== HELP ====================

@bot.message_handler(commands=['help'])
def send_help(message):
    help_text = f"""
📖 HELP

1. Click "📺 Subscribe & Get Reward"
2. Subscribe to my channel
3. Come back and click "✅ I Subscribed"
4. Get your FREE redeem code!

Questions? Contact {CREDIT_NAME}
"""
    bot.reply_to(message, help_text)

# ==================== ADMIN COMMANDS ====================

@bot.message_handler(commands=['stats'])
def show_stats(message):
    data = load_data()
    used_codes = load_used_codes()
    
    total_subscribers = len([u for u in data.values() if u.get("reward_claimed")])
    
    bot.reply_to(message, 
        f"""
📊 STATS:

👥 Total Users: {len(data)}
🎁 Rewards Claimed: {total_subscribers}
📝 Codes Used: {len(used_codes)}
        """
    )

# ==================== BOT START ====================

print("🤖 Reward Bot Starting...")
print(f"Channel: {CHANNEL_LINK}")
print(f"Available Codes: {len(REDEEM_CODES)}")

try:
    bot.infinity_polling(timeout=60, long_polling_timeout=60)
except Exception as e:
    print(f"Error: {e}")
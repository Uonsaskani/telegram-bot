
import sqlite3
import telebot
from telebot.types import ReplyKeyboardMarkup

TOKEN = "YOUR_BOT_TOKEN_HERE"

bot = telebot.TeleBot(TOKEN)

conn = sqlite3.connect("talent_bot.db", check_same_thread=False)
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS users (
    chat_id INTEGER PRIMARY KEY,
    username TEXT,
    result TEXT
)
""")
conn.commit()

questions = []

base_questions = [
    "وقتی یک مشکل سخت می‌بینی چه می‌کنی؟",
    "بیشتر دوست داری چه چیزی یاد بگیری؟",
    "اگر یک لپ‌تاپ قدرتمند داشته باشی چه کار می‌کنی؟",
    "از چه کاری بیشتر لذت می‌بری؟",
    "دوستانت بیشتر برای چه چیزی از تو کمک می‌خواهند؟",
    "کدام فعالیت برایت جذاب‌تر است؟",
    "در آینده دوست داری بیشتر چه کاری انجام دهی؟",
    "کدام مهارت را سریع‌تر یاد می‌گیری؟",
    "بیشتر وقتت را صرف چه چیزی می‌کنی؟",
    "اگر یک پروژه داشته باشی چه نقشی را انتخاب می‌کنی؟",
]

for i in range(30):
    q = base_questions[i % len(base_questions)]
    questions.append({
        "text": f"{i+1}) {q}",
        "options": [
            ("برنامه نویسی", "programming"),
            ("تولید محتوا", "content"),
            ("طراحی", "design"),
            ("کسب و کار", "business"),
        ]
    })

users = {}

def ask_question(chat_id):
    user = users[chat_id]

    if user["index"] >= len(questions):
        return show_result(chat_id)

    q = questions[user["index"]]

    kb = ReplyKeyboardMarkup(resize_keyboard=True)

    for txt, _ in q["options"]:
        kb.add(txt)

    bot.send_message(chat_id, q["text"], reply_markup=kb)

@bot.message_handler(commands=["start"])
def start(message):

    users[message.chat.id] = {
        "index": 0,
        "scores": {
            "programming": 0,
            "content": 0,
            "design": 0,
            "business": 0
        }
    }

    bot.send_message(
        message.chat.id,
        "🎯 به ربات استعدادیاب خوش آمدی!\nبه 30 سوال پاسخ بده."
    )

    ask_question(message.chat.id)

@bot.message_handler(commands=["result"])
def result_cmd(message):
    if message.chat.id in users:
        show_result(message.chat.id)

def show_result(chat_id):

    scores = users[chat_id]["scores"]

    total = sum(scores.values())

    if total == 0:
        total = 1

    ranking = sorted(scores.items(), key=lambda x: x[1], reverse=True)

    text = "🎯 نتیجه استعدادیابی\n\n"

    for talent, score in ranking:
        percent = round(score * 100 / total)
        text += f"• {talent}: {percent}%\n"

    best = ranking[0][0]

    text += "\n🧠 تحلیل:\n"

    if best == "programming":
        text += "شما استعداد بالایی در حل مسئله و برنامه نویسی دارید."
    elif best == "content":
        text += "شما در تولید محتوا و رسانه پتانسیل خوبی دارید."
    elif best == "design":
        text += "ذهن خلاق و هنری دارید."
    elif best == "business":
        text += "استعداد مدیریت و کسب و کار در شما پررنگ است."

    cur.execute(
        "INSERT OR REPLACE INTO users(chat_id, result) VALUES(?, ?)",
        (chat_id, text)
    )
    conn.commit()

    bot.send_message(chat_id, text)

@bot.message_handler(func=lambda m: True)
def handle_answer(message):

    if message.chat.id not in users:
        return

    user = users[message.chat.id]

    if user["index"] >= len(questions):
        return

    q = questions[user["index"]]

    for txt, talent in q["options"]:
        if message.text == txt:
            user["scores"][talent] += 1
            user["index"] += 1
            ask_question(message.chat.id)
            return

bot.infinity_polling(skip_pending=True)

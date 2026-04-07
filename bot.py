# bot.py
import discord
from discord.ext import commands
import sqlite3
import os

TOKEN = os.getenv("TOKEN")
GUILD_ID = None  # если нужен конкретный сервер
CHANNEL_ID = None  # если бот должен работать только в одном канале
REPLY_EVERY_N = 2  # отвечать каждые N сообщений``

intents = discord.Intents.default()
intents.message_content = True
intents.messages = True
bot = commands.Bot(command_prefix="!", intents=intents)

# --- база данных ---
conn = sqlite3.connect('memory.db')
c = conn.cursor()
c.execute('''CREATE TABLE IF NOT EXISTS phrases (id INTEGER PRIMARY KEY, text TEXT)''')
conn.commit()

message_counter = 0

# --- хелперы ---
def save_message(msg):
    c.execute("INSERT INTO phrases (text) VALUES (?)", (msg,))
    conn.commit()

def get_random_phrase():
    c.execute("SELECT text FROM phrases ORDER BY RANDOM() LIMIT 1")
    row = c.fetchone()
    return row[0] if row else None

# --- события ---
@bot.event
async def on_ready():
    print(f"{bot.user} готов!")

@bot.event
async def on_message(message):
    global message_counter
    if message.author.bot:
        return
    if CHANNEL_ID and message.channel.id != CHANNEL_ID:
        return

    save_message(message.content)
    message_counter += 1

    if message_counter >= REPLY_EVERY_N:
        reply = get_random_phrase()
        if reply:
            await message.channel.send(reply)
        message_counter = 0

    await bot.process_commands(message)

# --- команды управления ---
@bot.command()
async def say(ctx, *, text):
    """Сказать то, что нужно прямо сейчас"""
    await ctx.send(text)

@bot.command()
async def memory(ctx):
    """Показать количество сохраненных фраз"""
    c.execute("SELECT COUNT(*) FROM phrases")
    count = c.fetchone()[0]
    await ctx.send(f"Сохранено {count} фраз.")

@bot.command()
async def interval(ctx, n: int = None):
    """Показать или изменить интервал REPLY_EVERY_N"""
    global REPLY_EVERY_N
    if n:
        REPLY_EVERY_N = n
        await ctx.send(f"Интервал изменен на {n} сообщений")
    else:
        await ctx.send(f"Текущий интервал: {REPLY_EVERY_N} сообщений")

bot.run(TOKEN)
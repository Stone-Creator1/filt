import re
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, CallbackQueryHandler, Updater
from telegram import Update
from telegram.ext import ContextTypes
import sqlite3

# Bot tokeni we admin ID
BOT_TOKEN = "8222869539:AAF4FBhIfSTqazlpgtVO7Tg4YyLUOo10Y44"  # BotFather-dan alnan tokeni giriziň
ADMIN_IDS = [7194433458]  # Admin ID-leri (öz ID-iňizi giriziň)

# SQLite ma'lumat bazasyny döretmek we ulanmak
def init_db():
    conn = sqlite3.connect('filters.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS filters
                 (keyword TEXT PRIMARY KEY, response TEXT)''')
    conn.commit()
    conn.close()

# /start komandasy
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("Meni chata goş", url=f"https://t.me/{context.bot.username}?startgroup=start")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(
        "Salam☺️. Men Türkmenistanda ilkinji döredilen reklama etdirmeýän bot 🫡. Siz bul bot arkaly grupbanyz reklamasyz saklap bilersiniz 💪🏻.",
        reply_markup=reply_markup
    )

# /addfilter komandasy
async def add_filter(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("Bu komandy diňe adminler ulanyp biler ❌")
        return
    
    args = context.args
    if len(args) < 2:
        await update.message.reply_text("Dogry format: /addfilter <söz> <jogap>")
        return
    
    keyword = args[0].lower()
    response = " ".join(args[1:])
    
    conn = sqlite3.connect('filters.db')
    c = conn.cursor()
    c.execute("INSERT OR REPLACE INTO filters (keyword, response) VALUES (?, ?)", (keyword, response))
    conn.commit()
    conn.close()
    
    await update.message.reply_text("Filter üstünlikli goşuldy ✅")

# /delfilter komandasy
async def del_filter(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id not in ADMIN_IDS:
        await update.message.reply_text("Bu komandy diňe adminler ulanyp biler ❌")
        return
    
    if not context.args:
        await update.message.reply_text("Dogry format: /delfilter <söz>")
        return
    
    keyword = context.args[0].lower()
    
    conn = sqlite3.connect('filters.db')
    c = conn.cursor()
    c.execute("DELETE FROM filters WHERE keyword = ?", (keyword,))
    conn.commit()
    conn.close()
    
    await update.message.reply_text("Filter üstünlikli aýryldy ✅")

# Ssyłka pozuw we filter jogap funksiýasy
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message
    user = update.effective_user
    chat_id = update.effective_chat.id
    
    # Admin ýa-da owner statusyny barlaýas
    member = await context.bot.get_chat_member(chat_id, user.id)
    if member.status in ['administrator', 'creator']:
        return
    
    # Ssyłka barlagy
    if message.entities:
        for entity in message.entities:
            if entity.type in ["url", "text_link"]:
                await message.delete()
                await context.bot.send_message(
                    chat_id=chat_id,
                    text=f"@{user.username or user.first_name} Chatda reklama gadagan ❌. Chat düzgünlerini bozmalyň"
                )
                return
    
    # Filter barlagy
    if message.text:
        text = message.text.lower()
        conn = sqlite3.connect('filters.db')
        c = conn.cursor()
        c.execute("SELECT keyword, response FROM filters")
        filters = c.fetchall()
        conn.close()
        
        for keyword, response in filters:
            if keyword in text:
                await message.reply_text(response)
                break

def main():
    # Ma'lumat bazasyny başlat
    init_db()
    
    # Bot applikasiýasyny döret
    application = Application.builder().token(BOT_TOKEN).build()
    
    # Komandalary goş
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("addfilter", add_filter))
    application.add_handler(CommandHandler("delfilter", del_filter))
    
    # Habar işläp çykjy
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # Boty başlat
    application.run_polling()

if __name__ == '__main__':
    main()
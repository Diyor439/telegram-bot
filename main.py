import os
import yt_dlp
from telegram import Update
from telegram.ext import (
    ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters
)

# === TOKEN va ADMIN ID ===
TOKEN = os.environ.get("8239022435:AAFVd9YYT9DcwdbKVlvF70VJ-nDjbLqGHfY")
ADMIN_ID = int(os.environ.get("5925757661", "0"))

# === Oddiy ma'lumotlar uchun xotira ===
USERS = set()
DOWNLOAD_COUNT = 0

# === START komandasi ===
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global USERS
    user = update.effective_user
    USERS.add(user.id)
    await update.message.reply_text(
        "👋 Salom!\nMenga YouTube, Instagram, TikTok, Facebook yoki Snapchat link yuboring — men videoni sizga yuklab beraman 🎬"
    )

# === VIDEO YUKLAB OLISH FUNKSIYASI ===
async def download_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global DOWNLOAD_COUNT
    url = update.message.text.strip()

    # Tekshirish — bu haqiqiy video linkmi
    supported = ["youtube.com", "youtu.be", "instagram.com", "tiktok.com", "facebook.com", "fb.watch", "snapchat.com"]
    if not any(s in url for s in supported):
        await update.message.reply_text("⚠️ Faqat YouTube, Instagram, TikTok, Facebook yoki Snapchat link yuboring.")
        return

    await update.message.reply_text("⏳ Yuklab olayapman, biroz kuting...")

    try:
        # Video yuklab olish sozlamalari
        ydl_opts = {
            'outtmpl': 'video.%(ext)s',
            'format': 'mp4',
            'quiet': True,
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)

        # Telegramga yuborish
        title = info.get('title', 'Video')
        await update.message.reply_video(video=open(filename, 'rb'), caption=f"{title}")
        os.remove(filename)

        DOWNLOAD_COUNT += 1

    except Exception as e:
        await update.message.reply_text(f"❌ Yuklab olishda xatolik:\n{e}")

# === ADMIN PANEL ===
async def admin(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if user_id != ADMIN_ID:
        await update.message.reply_text("🚫 Siz admin emassiz!")
        return

    text = (
        "🛠 <b>Admin panel</b>\n\n"
        f"👥 Foydalanuvchilar: <b>{len(USERS)}</b>\n"
        f"⬇️ Yuklab olingan videolar: <b>{DOWNLOAD_COUNT}</b>\n\n"
        "/broadcast — barcha foydalanuvchilarga xabar yuborish\n"
        "/stop — botni to‘xtatish"
    )

    await update.message.reply_text(text, parse_mode="HTML")

# === BROADCAST ===
async def broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id != ADMIN_ID:
        await update.message.reply_text("🚫 Siz admin emassiz!")
        return

    if not context.args:
        await update.message.reply_text("Xabarni kiriting: /broadcast XABAR")
        return

    message = " ".join(context.args)
    success = 0

    for uid in USERS:
        try:
            await context.bot.send_message(uid, message)
            success += 1
        except:
            pass

    await update.message.reply_text(f"✅ {success} ta foydalanuvchiga yuborildi.")

# === STOP ===
async def stop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id != ADMIN_ID:
        await update.message.reply_text("🚫 Siz admin emassiz!")
        return

    await update.message.reply_text("🛑 Bot to‘xtatildi.")
    os._exit(0)

# === BOTNI ISHGA TUSHIRISH ===
if __name__ == "__main__":
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("admin", admin))
    app.add_handler(CommandHandler("broadcast", broadcast))
    app.add_handler(CommandHandler("stop", stop))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, download_video))

    print("✅ Bot ishga tushdi — universal yuklovchi + admin panel")
    app.run_polling()

import os
import threading
from http.server import SimpleHTTPRequestHandler, HTTPServer
import yt_dlp
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = "8876964010:AAGrFaiTQDXWLYtFznn-RyQsoXUeGAROT1Q"


# دالة خادم الويب الوهمي لإرضاء سيرفر Render (اتركها كما هي)
def run_dummy_server():
    port = int(os.environ.get("PORT", 8080))
    server = HTTPServer(('0.0.0.0', port), SimpleHTTPRequestHandler)
    print(f"Dummy web server started on port {port}")
    server.serve_forever()


# دالة تحميل الصوت الاحترافية باستخدام yt-dlp
def download_audio_ytdlp(url):
    print("Fetching audio via yt-dlp...")
    # إعدادات مخصصة لتحميل الصوت الأصلي بأعلى جودة وتجنب الحظر
    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': 'downloads/%(title)s.%(ext)s',  # حفظ الملف في مجلد مؤقت
        'nocheckcertificate': True,
        'quiet': True,

        'http_headers': {
            'Cookie': 'LOGIN_INFO=AFmmF2swRQIgCtcYnArNcDqJi3bkruQGxsEgxaYl2h55-p4pH7QvevcCIQC5oKtwL_QZvRL1JrFijtSA51Bjg8Su5GPE9MAqGDUAgw:QUQ3MjNmelZGTm1yeFhqWXZwQjFYTkE0cUwyU2dTWm15S25XX3VpdmcxOXVQOU5SS2hjRmJuREFGeHppZ253RGRlbDhJNnYtNWd0V3F3WlFMQW5EUUlRVUVOYUF4WURnclc0b1YwSG9wVDlzSXM0YV9xeVdRMVJQUUJ0S0lLUDRCakFtdXdKX0xoaVZISlNOaWNEOU5pZURoOXBWNHMzekVn; __Secure-3PAPISID=9tcPdGgnii7OCD1y/A30VppVDA1_pQa888;'
        }
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            file_path = ydl.prepare_filename(info)
            return file_path, info.get('title', 'Audio')
    except Exception as e:
        print(f"Error downloading via yt-dlp: {e}")
        return None, None


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "أهلاً بك في بوت تحميل الأغاني الذكي! 🎵\nأرسل لي رابط الفيديو وسأقوم بتحميل الصوت منه فوراً وبأعلى جودة.")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_url = update.message.text
    await update.message.reply_text("جاري تحميل الصوت بأعلى جودة ممكنة... ⏳")

    # استدعاء أداة التحميل الاحترافية وتخزين مسار الملف واسمه
    file_path, video_title = download_audio_ytdlp(user_url)

    if file_path and os.path.exists(file_path):
        await update.message.reply_text("جاري رفع الأغنية إلى تليجرام... 📤")

        with open(file_path, 'rb') as audio_file:
            await context.bot.send_audio(
                chat_id=update.effective_chat.id,
                audio=audio_file,
                title=video_title,
                read_timeout=60
            )

        # تنظيف السيرفر وحذف الملف بعد الإرسال
        if os.path.exists(file_path):
            os.remove(file_path)
    else:
        await update.message.reply_text("عذراً، فشل تحميل الصوت. تأكد من صحة الرابط أو جرب لاحقاً! ❌")


def main():
    # تشغيل خادم الويب الوهمي لـ Render
    threading.Thread(target=run_dummy_server, daemon=True).start()

    app = Application.builder().token(TOKEN).read_timeout(60).write_timeout(60).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("البوت يعمل الآن ومستعد لاستقبال الروابط...")
    app.run_polling()


if __name__ == '__main__':
    main()

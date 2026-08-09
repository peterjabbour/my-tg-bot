from pytubefix import YouTube as Yt
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import os
import threading
from http.server import SimpleHTTPRequestHandler, HTTPServer

TOKEN = "8876964010:AAGrFaiTQDXWLYtFznn-RyQsoXUeGAROT1Q"


def get_valid_youtube_video(url):
    try:
        # إضافة خيار تسجيل الدخول الآمن لمنع حظر السيرفرات
        video = Yt(url, use_oauth=True, allow_oauth=True)
        print(f" found {video.title}")
        return video
    except Exception as e:
        print(f"video not found due to: {e}")
        return None



def download_as_audio(video):
    print("fetching audio from youtube video")
    audio = video.streams.filter(only_audio=True).get_audio_only()
    if audio:
        print("downloading audio from youtube video")
        # التعديل هنا: تخزين مسار الملف المُنزل في متغير
        file_path = audio.download()
        print("audio downloaded")
        return file_path  # نعيد المسار للبوت ليعرف مكان الملف
    else:
        print("no audio found")
        return None


# دالة الترحيب عندما يكتب المستخدم /start في البوت
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "أهلاً بك في بوت تحميل الأغاني من يوتيوب! 🎵\nأرسل لي أي رابط فيديو وسأقوم بتحميل الصوت منه فوراً.")


# دالة استقبال الروابط ومعالجتها
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_url = update.message.text  # جلب الرابط المرسل من التليجرام

    await update.message.reply_text("جاري فحص الرابط والتحضير للتحميل... ⏳")

    # 1. فحص الرابط باستخدام دالتك
    video = get_valid_youtube_video(user_url)

    if video:
        await update.message.reply_text(f"تم العثور على: {video.title}\nجاري تحميل الصوت الآن... 🚀")

        # 2. تحميل الصوت وجلب مساره
        file_path = download_as_audio(video)

        if file_path:
            await update.message.reply_text("جاري رفع الملف إلى تليجرام... 📤")

            # 3. إرسال الملف الصوتي للمستخدم داخل المحادثة
            with open(file_path, 'rb') as audio_file:
                await context.bot.send_audio(chat_id=update.effective_chat.id, audio=audio_file, title=video.title,read_timeout=60)

            # 4. تنظيف السيرفر/الكمبيوتر وحذف الملف بعد إرساله لكي لا يملأ مساحة جهازك
            if os.path.exists(file_path):
                os.remove(file_path)
        else:
            await update.message.reply_text("عذراً، فشل تحميل الصوت من هذا الفيديو.")
    else:
        await update.message.reply_text("عذراً، الرابط غير صحيح أو الفيديو غير متاح! ❌")

def run_dummy_server():
    # Render يمنح السيرفر رقم منفذ تلقائي في بيئته، إذا لم يجده نستخدم 8080 كافتراضي
    port = int(os.environ.get("PORT", 8080))
    server = HTTPServer(('0.0.0.0', port), SimpleHTTPRequestHandler)
    print(f"Dummy web server started on port {port}")
    server.serve_forever()

def main():
    threading.Thread(target=run_dummy_server, daemon=True).start()
    # بناء وتشغيل البوت باستخدام الـ Token
    app = Application.builder().token(TOKEN).read_timeout(60).write_timeout(60).build()

    # ربط الأوامر والرسائل بالدوال الخاصة بها
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("البوت يعمل الآن ومستعد لاستقبال الروابط...")
    app.run_polling()


if __name__ == '__main__':
    main()

import os
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import replicate

# إعدادات الـ Logs لمراقبة السيرفر
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

# جلب المفاتيح السرية من البيئة المحيطة (Environment Variables)
BOT_TOKEN = os.getenv("BOT_TOKEN")
REPLICATE_API_TOKEN = os.getenv("REPLICATE_API_TOKEN")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """ رسالة الترحيب عند تشغيل البوت """
    await update.message.reply_text("أهلاً بك يا صهيب في بوت توضيح الصور! 🚀\nأرسل لي أي صورة الآن وسأقوم بتحسين جودتها وتوضيحها فوراً.")

async def enhance_image(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """ استقبال الصورة ومعالجتها عبر Replicate """
    # التأكد من وجود صورة في الرسالة
    if not update.message.photo:
        await update.message.reply_text("الرجاء إرسال صورة صالحة.")
        return

    status_message = await update.message.reply_text("جاري استلام الصورة وبدء عملية التوضيح... انتظر قليلاً ⏳")
    
    try:
        # جلب أعلى جودة للصورة المرسلة
        photo_file = await update.message.photo[-1].get_file()
        photo_url = photo_file.file_path

        # تشغيل نموذج الذكاء الاصطناعي لتوضيح الصور (GFPGAN)
        output = replicate.run(
            "tencentarc/gfpgan:9283208cc256195e358ffb66912183017775228a6144d47af21bb5c2d7251090",
            input={"img": photo_url, "version": "v1.4", "scale": 2}
        )

        if output:
            await status_message.delete()
            await update.message.reply_photo(photo=output, caption="تفضل يا صهيب! هذه هي صورتك بعد التوضيح والتحسين ✨")
        else:
            await status_message.edit_text("عذراً، فشل نظام الذكاء الاصطناعي في معالجة الصورة.")

    except Exception as e:
        logger.error(f"Error enhancing image: {e}")
        await status_message.edit_text("حدث خطأ أثناء معالجة الصورة. تأكد من إعداد مفتاح Replicate بشكل صحيح.")

def main():
    """ تشغيل البوت """
    if not BOT_TOKEN:
        logger.error("BOT_TOKEN controls are missing!")
        return

    # بناء التطبيق وربطه بالتوكن
    application = Application.builder().token(BOT_TOKEN).build()

    # إضافة الأوامر والمستقبلات
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.PHOTO, enhance_image))

    # تشغيل البوت لاستقبال الرسائل (Polling)
    logger.info("Bot started successfully...")
    application.run_polling()

if __name__ == '__main__':
    main()

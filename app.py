import os
import re
import requests
import tempfile
from yt_dlp import YoutubeDL
from dotenv import load_dotenv
load_dotenv()
from telegram import (
    Update,
    InputMediaPhoto,
    InputMediaVideo,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
from telegram.ext import (
    ApplicationBuilder,
    MessageHandler,
    CallbackQueryHandler,
    filters,
    ContextTypes,
)

# ───────────────────────────────
# CONFIGURACIÓN DEL BOT
# ───────────────────────────────
BOT_TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_ID = os.getenv("CHANNEL_ID")
TWITTER_REGEX = r"(https?://(?:www\.)?(?:twitter|x)\.com/[^\s]+)"

# ───────────────────────────────
# FUNCIÓN: DESCARGAR CONTENIDO DE TWITTER/X
# ───────────────────────────────
def download_twitter_media(url):
    import json

    api_url = re.sub(r"(https?://)(?:www\.)?(twitter|x)\.com", r"\1api.vxtwitter.com", url)

    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        response = requests.get(api_url, headers=headers, timeout=10)

        try:
            data = response.json()
        except json.JSONDecodeError:
            raise Exception("La API no devolvió datos válidos (posiblemente HTML o bloqueado).")

        if "mediaURLs" not in data and "media_extended" not in data:
            raise Exception("No se encontró contenido multimedia en este tweet.")

        title = data.get("text", "")

        # 🧹 Limpiar el texto quitando links acortados tipo t.co/xxxxx
        title = re.sub(r"https?://t\.co/\S+", "", title).strip()

        media_urls = data.get("mediaURLs") or []

        # Manejo extendido de imágenes o videos
        if not media_urls and "media_extended" in data:
            for media_item in data["media_extended"]:
                if "url" in media_item:
                    media_urls.append(media_item["url"])

        if not media_urls:
            raise Exception("El tweet no contiene imágenes ni videos descargables.")

        media_files = []
        for media_url in media_urls:
            filename = os.path.join(tempfile.gettempdir(), os.path.basename(media_url.split("?")[0]))
            with open(filename, "wb") as f:
                f.write(requests.get(media_url, headers=headers).content)
            media_files.append(filename)

        return media_files, title

    except Exception as e:
        raise Exception(f"No se pudo extraer el contenido: {e}")

# ───────────────────────────────
# FUNCIÓN: MANEJAR MENSAJE ENVIADO AL BOT
# ───────────────────────────────
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    match = re.search(TWITTER_REGEX, text)
    
    if not match:
        await update.message.reply_text("Por favor, envía un enlace válido de Twitter o X 🐦")
        return
    
    twitter_url = match.group(0)
    await update.message.reply_text("⏳ Descargando contenido de X...")

    try:
        media_files, title = download_twitter_media(twitter_url)

        # Obtener nombre del autor desde el enlace
        username = twitter_url.split("/")[3] if len(twitter_url.split("/")) > 3 else "AutorDesconocido"

        # Diseño del mensaje con formato HTML limpio
        caption = (
            f"<b>🗒️❰𝗔𝗖𝗧𝗨𝗔𝗟𝗜𝗭𝗔𝗖𝗜𝗢𝗡❱</b>\n"
            f"{title}\n\n"
            f"<b>📚 Fuente:</b> {username}\n"
            f"📌 @NoticiasAnimeNews"
        )
        
        # Clasificar archivos multimedia
        image_exts = (".jpg", ".jpeg", ".png", ".webp")
        video_exts = (".mp4", ".mov", ".mkv", ".avi")
        images = [f for f in media_files if f.endswith(image_exts)]
        videos = [f for f in media_files if f.endswith(video_exts)]

        # Crear botones interactivos
        keyboard = [
            [InlineKeyboardButton("🌐 Ver en X", url=twitter_url)],
            [
                InlineKeyboardButton("📤 Reenviar al canal", callback_data="send_channel"),
                InlineKeyboardButton("🗑 Eliminar", callback_data="delete_msg")
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        # Enviar vista previa al usuario con botones
        if images:
            first_img = open(images[0], "rb")
            await update.message.reply_photo(
                photo=first_img,
                caption=caption,
                reply_markup=reply_markup,
                parse_mode="HTML"
            )
        elif videos:
            first_vid = open(videos[0], "rb")
            await update.message.reply_video(
                video=first_vid,
                caption=caption,
                reply_markup=reply_markup,
                parse_mode="HTML"
            )
        else:
            await update.message.reply_text("❌ No se encontró contenido multimedia.", reply_markup=reply_markup)

        # Guardar los datos del último contenido en el contexto del usuario
        context.user_data["last_media"] = {
            "files": media_files,
            "caption": caption
        }

    except Exception as e:
        await update.message.reply_text(f"❌ Error al descargar: {e}")

# ───────────────────────────────
# FUNCIÓN: MANEJAR BOTONES
# ───────────────────────────────
async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    data = query.data
    if data.startswith("send_channel"):
        last_media = context.user_data.get("last_media")
        if not last_media:
            await query.edit_message_caption(caption="⚠️ No hay contenido para enviar.")
            return
        
        caption = last_media["caption"]
        files = last_media["files"]

        image_exts = (".jpg", ".jpeg", ".png", ".webp")
        video_exts = (".mp4", ".mov", ".mkv", ".avi")
        images = [f for f in files if f.endswith(image_exts)]
        videos = [f for f in files if f.endswith(video_exts)]

        try:
            if images:
                media_group = []
                for i, img_path in enumerate(images[:10]):
                    if i == 0:
                        media_group.append(InputMediaPhoto(media=open(img_path, "rb"), caption=caption, parse_mode="HTML"))
                    else:
                        media_group.append(InputMediaPhoto(media=open(img_path, "rb")))
                await context.bot.send_media_group(chat_id=CHANNEL_ID, media=media_group)

            elif videos:
                await context.bot.send_video(
                    chat_id=CHANNEL_ID,
                    video=open(videos[0], "rb"),
                    caption=caption,
                    parse_mode="HTML"
                )

            await query.edit_message_caption(caption=f"{caption}\n\n✅ Post enviado al canal.", parse_mode="HTML")
        except Exception as e:
            await query.edit_message_caption(caption=f"❌ Error al enviar: {e}", parse_mode="HTML")

    elif data == "delete_msg":
        try:
            await query.message.delete()
        except:
            pass

# ───────────────────────────────
# FUNCIÓN PRINCIPAL: INICIAR BOT
# ───────────────────────────────
def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.add_handler(CallbackQueryHandler(button_callback))
    print("🤖 Bot con botones iniciado y formato limpio activo...")
    app.run_polling()

if __name__ == "__main__":
    main()

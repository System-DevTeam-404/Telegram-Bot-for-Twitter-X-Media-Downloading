# 🤖 **Telegram Bot – Twitter/X Media Downloader**

Bot de Telegram desarrollado en **Python** que permite descargar imágenes y videos desde enlaces de **Twitter/X**, mostrar una vista previa al usuario y reenviar el contenido a un canal de Telegram mediante botones interactivos.

---

<p align="center">
  <img src="assets/image.png" width="450">
</p>

---

## ✨ **Funcionalidades**

- 📥 Descarga automática de imágenes y videos desde Twitter/X  
- 🖼 Vista previa del contenido descargado  
- 📤 Botón para reenviar el contenido a un canal de Telegram  
- 🗑 Botón para eliminar el mensaje  
- 🌐 Botón para abrir el tweet original en Twitter/X  
- ⚡ Uso de la API pública **vxtwitter** para extraer contenido multimedia  
- 🧠 Soporte para múltiples imágenes o videos por tweet  

---

## 🛠 **Tecnologías Utilizadas**

- **Python 3.10+**
- **python-telegram-bot**
- **requests**
- **yt-dlp**
- **Telegram Bot API**

---

## ⚙️ **Instalación y Configuración**

### **1️⃣ Clonar el repositorio**
```bash
git clone https://github.com/System-DevTeam-404/Telegram-Bot-for-Twitter-X-Media-Downloading.git
cd Telegram-Bot-for-Twitter-X-Media-Downloading
```

---

### **2️⃣ Crear un entorno virtual (opcional pero recomendado)**
```bash
python -m venv venv
source venv/bin/activate  # Linux / Mac
venv\Scripts\activate     # Windows
```
Dentro del .env podrias colocar:
```bash
BOT_TOKEN = "TU_TOKEN_DE_TELEGRAM"
CHANNEL_ID = "@TuCanalDeTelegram"
```
Con esto podras configurar la conexion de token y el id de tu canal con el bot, siempre en cuando no quieras usar el **paso 4️⃣** no quieras modificar el app.py

### **3️⃣ Instalar dependencias**
```bash
pip install -r requirements.txt
```

### **4️⃣ Configurar el bot**
```bash
BOT_TOKEN = "TU_TOKEN_DE_TELEGRAM"
CHANNEL_ID = "@TuCanalDeTelegram"
```

### **▶️ Ejecución del Bot**
```bash
python app.py
```

## Uso

1. Enviar un enlace de **Twitter/X** al bot  
2. Esperar la descarga y vista previa del contenido  
3. Utilizar los botones disponibles para:
   - Publicar el contenido en el canal
   - Eliminar el mensaje
   - Abrir el tweet original

---

## Créditos

Proyecto desarrollado por **ReiSenpai**  
GitHub: https://github.com/ReiSenpai  

Mantenido y extendido por el equipo **System-DevTeam-404**.

---

## Licencia

Este proyecto se distribuye bajo la licencia **MIT**.  
Puede ser utilizado, modificado y distribuido libremente con fines educativos o personales.

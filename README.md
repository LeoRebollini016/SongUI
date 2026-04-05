# 🎵 Song Downloader

Una aplicación de escritorio moderna para buscar y descargar canciones desde YouTube, directamente en la carpeta que elijas y en el formato de audio que prefieras.

Construida con Python, tkinter y [yt-dlp](https://github.com/yt-dlp/yt-dlp).

---

## ✨ Funcionalidades

- 🔍 **Buscá por nombre o pegá una URL de YouTube** — muestra los 5 mejores resultados al instante
- 🎧 **Múltiples formatos de audio** — MP3, FLAC, WAV, M4A, OPUS, WEBM
- 📁 **Carpeta de descarga personalizada** — elegí cualquier carpeta desde el explorador de archivos; tu elección se guarda entre sesiones
- 📊 **Progreso en tiempo real** — barra de progreso con velocidad de descarga y tiempo estimado
- 🎨 **Interfaz moderna** — panel de log oscuro, mensajes con colores y barra de estado

---

## 📸 Captura de pantalla

<img width="637" height="717" alt="SongUi" src="https://github.com/user-attachments/assets/4bb960fd-7e29-44bc-a317-a3fb00848ae8" />


---

## 🚀 Cómo empezar

### Requisitos previos

- Python 3.10+
- [FFmpeg](https://ffmpeg.org/download.html) instalado y disponible en el `PATH` del sistema (necesario para la conversión de audio)

### Instalación

```bash
# 1. Clonar el repositorio
git clone https://github.com/your-username/SongUI.git
cd SongUI

# 2. (Opcional) Crear y activar un entorno virtual
python -m venv .venv
.venv\Scripts\activate   # Windows
source .venv/bin/activate  # macOS / Linux

# 3. Instalar dependencias
pip install yt-dlp
```

### Ejecutar

```bash
python download_song_gui.py
```

---

## 📦 Compilar un `.exe` standalone (Windows)

Podés empaquetar la app en un solo ejecutable con PyInstaller:

```bash
pip install pyinstaller
pyinstaller --onefile --windowed download_song_gui.py
```

El resultado quedará en la carpeta `dist/`.

> **Nota:** FFmpeg debe estar instalado en la máquina destino para que la conversión de audio funcione.

---

## 🛠️ Cómo funciona

1. **Búsqueda** — la app llama a `yt-dlp` con el prefijo `ytsearch5:` para consultar YouTube y obtener los 5 videos más relevantes sin descargar nada.
2. **Selección** — los resultados se muestran en una lista con título, canal y duración.
3. **Descarga** — al elegir un resultado y hacer click en Download, `yt-dlp` obtiene el mejor stream de audio disponible y se lo pasa a FFmpeg, que lo convierte al formato elegido.
4. **Guardado** — el archivo se guarda en la carpeta seleccionada (por defecto `~/Downloads`). La elección de carpeta se persiste en `~/.songdownloader_config.json` entre sesiones.

Todo el trabajo de red y conversión corre en un hilo en segundo plano, por lo que la interfaz se mantiene siempre responsiva.

---

## ⚙️ Formatos soportados

| Formato | Descripción |
|---------|-------------|
| `mp3`  | 192 kbps, amplia compatibilidad |
| `flac` | Sin pérdida (lossless) |
| `wav`  | PCM sin compresión |
| `m4a`  | Contenedor AAC |
| `opus` | Alta calidad a bajo bitrate |
| `webm` | Formato nativo web |

---

## 📋 Dependencias

| Paquete | Función |
|---------|---------|
| [yt-dlp](https://github.com/yt-dlp/yt-dlp) | Motor de búsqueda y descarga de YouTube |
| [tkinter](https://docs.python.org/3/library/tkinter.html) | Framework de GUI (incluido en Python) |
| [FFmpeg](https://ffmpeg.org/) | Conversión de audio (externo, debe instalarse por separado) |

---

## 📄 Licencia

MIT — libre para usar, modificar y distribuir.

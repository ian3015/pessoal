import os
import re
import yt_dlp
import imageio_ffmpeg as ffmpeg
from flask import Flask, request, jsonify
from flask_cors import CORS
from plyer import notification
import glob
import subprocess

app = Flask(__name__)
CORS(app)

# 1. Configurações de Caminhos
FFMPEG_PATH = ffmpeg.get_ffmpeg_exe()
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DOWNLOAD = os.path.join(BASE_DIR, 'downloads_youtube')
PATH_MUSICAS = os.path.join(ROOT_DOWNLOAD, 'Musicas')
PATH_VIDEOS = os.path.join(ROOT_DOWNLOAD, 'Videos')

# Criar pastas
for pasta in [PATH_MUSICAS, PATH_VIDEOS]:
    os.makedirs(pasta, exist_ok=True)

def limpar_nome(nome):
    return re.sub(r'[\\/*?:"<>|]', "", nome).strip()

def abrir_pasta_e_selecionar(caminho_arquivo):
    """Abre o Windows Explorer e destaca o arquivo recém-baixado."""
    try:
        # Comando específico do Windows para abrir pasta e selecionar arquivo
        subprocess.run(['explorer', '/select,', os.path.normpath(caminho_arquivo)])
    except Exception as e:
        print(f"Erro ao abrir pasta: {e}")

def limpar_imagens_restantes(pasta):
    extensoes = ['*.jpg', '*.jpeg', '*.webp', '*.png']
    for ext in extensoes:
        for arquivo in glob.glob(os.path.join(pasta, ext)):
            try:
                os.remove(arquivo)
            except: pass

def enviar_notificacao(titulo, tipo):
    try:
        notification.notify(
            title=f"{tipo} Baixado! ✅",
            message=f"{titulo}",
            app_name="Media Downloader Pro",
            timeout=5
        )
    except: pass

@app.route('/download', methods=['POST'])
def download():
    data = request.json
    url = data.get('url')
    mode = data.get('mode')
    
    pasta_destino = PATH_MUSICAS if mode == 'audio' else PATH_VIDEOS
    label_tipo = "Música" if mode == 'audio' else "Vídeo"
    extensao_final = "mp3" if mode == 'audio' else "mp4"

    ydl_opts = {
        'ffmpeg_location': FFMPEG_PATH,
        'noplaylist': True,
        'outtmpl': f'{pasta_destino}/%(title)s.%(ext)s',
        'quiet': False,
    }

    if mode == 'audio':
        ydl_opts.update({
            'format': 'bestaudio/best',
            'writethumbnail': True,
            'postprocessors': [
                {'key': 'FFmpegExtractAudio', 'preferredcodec': 'mp3', 'preferredquality': '192'},
                {'key': 'FFmpegThumbnailsConvertor', 'format': 'jpg'},
                {'key': 'EmbedThumbnail'},
                {'key': 'FFmpegMetadata', 'add_chapters': True},
            ],
            'postprocessor_args': ['-id3v2_version', '3'],
            'keepvideo': False,
        })
    else:
        ydl_opts['format'] = 'bestvideo+bestaudio/best'

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            titulo_original = info.get('title', 'Arquivo')
            titulo_limpo = limpar_nome(titulo_original)
            
        # Caminho completo do arquivo final para o Explorer abrir
        arquivo_final = os.path.join(pasta_destino, f"{titulo_limpo}.{extensao_final}")
        
        limpar_imagens_restantes(pasta_destino)
        enviar_notificacao(titulo_limpo, label_tipo)
        
        # A MÁGICA: Abre a pasta e seleciona o arquivo automaticamente
        abrir_pasta_e_selecionar(arquivo_final)
        
        return jsonify({"status": "Sucesso", "mensagem": "Concluído!"}), 200

    except Exception as e:
        return jsonify({"status": "Erro", "detalhes": str(e)}), 500

if __name__ == "__main__":
    app.run(port=5000)

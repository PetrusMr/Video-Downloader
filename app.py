import re
import os
import sys
from PySide6.QtWidgets import QApplication, QWidget, QLineEdit, QPushButton, QLabel, QFormLayout, QFileDialog
import subprocess

def sanitizar_nome_arquivo(nome_arquivo):
    nome_arquivo = re.sub(r'[<>:"/\\|?*]', '_', nome_arquivo)
    nome_arquivo = nome_arquivo.strip()
    return nome_arquivo

def baixar_video():
    url = link.text()
    if not url:
        status.setText("Digite uma URL!")
        return

    try:
        pasta_video = QFileDialog.getExistingDirectory(w, "Escolher diretório de destino")
        
        if not pasta_video:
            status.setText("Nenhum diretório escolhido!")
            return
        
        # Local dos arquivos (empacotado ou não)
        if getattr(sys, 'frozen', False):
            base_path = sys._MEIPASS
        else:
            base_path = os.path.dirname(__file__)
        yt_dlp_path = os.path.join(base_path, "yt-dlp.exe")
        ffmpeg_path = os.path.join(base_path, "ffmpeg.exe")   # ← adicionado
        ffprobe_path = os.path.join(base_path, "ffprobe.exe") # ← adicionado

        # Validar
        if not os.path.exists(yt_dlp_path):
            status.setText("yt-dlp.exe não encontrado!")
            return

        if not os.path.exists(ffmpeg_path) or not os.path.exists(ffprobe_path):
            status.setText("ffmpeg.exe ou ffprobe.exe não encontrados!")
            return
        
        # Template do yt-dlp (NÃO sanitizar!)
        caminho_video = os.path.join(pasta_video, "%(title)s.%(ext)s")
        caminho_video = caminho_video.replace("\\", "/")

        status.setText("Baixando...")

        # Executar yt-dlp usando ffmpeg local
        subprocess.run([
            yt_dlp_path,
            "--ffmpeg-location", base_path,  # ffmpeg e ffprobe estão aqui
            "-o", caminho_video,
            url
        ])

        status.setText("Download concluído!")
    except Exception as e:
        status.setText(f"Erro: {e}")

app = QApplication([])

w = QWidget()
layout = QFormLayout()

link = QLineEdit()
link.setPlaceholderText("Cole a URL do vídeo aqui")
button = QPushButton('Confirmar')
button.clicked.connect(baixar_video)
status = QLabel("")

layout.addRow("URL:", link)
layout.addRow(button)
layout.addRow(status)

w.setLayout(layout)
w.setWindowTitle("Video Downloader Simples")
w.show()
app.exec()

import re
import os
import sys
import subprocess
from PySide6.QtWidgets import QApplication, QWidget, QLineEdit, QPushButton, QLabel, QFormLayout, QFileDialog, QComboBox, QVBoxLayout
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QPalette

def sanitizar_nome_arquivo(nome_arquivo):
    nome_arquivo = re.sub(r'[<>:"/\\|?*]', '_', nome_arquivo)
    nome_arquivo = nome_arquivo.strip()
    return nome_arquivo

def buscar_video():
    url = link.text()
    if not url:
        status.setText("Digite uma URL!")
        return
    
    try:
        
        result = subprocess.run(
            ["yt-dlp", "-F", url],
            capture_output=True, text=True
        )

        if result.returncode != 0:
            status.setText(f"Erro ao buscar informações: {result.stderr}")
            return

        
        formats = []
        for line in result.stdout.splitlines():
            if line.startswith("format code"):
                continue  # Ignora o cabeçalho
            match = re.match(r"(\d+)\s+([^\s]+)\s+(\d+)[^\d]*(\d+)[^\d]*(\d+)", line)
            if match:
                code, format_type, resolution, fps, size = match.groups()
                formats.append((code, f"{format_type} - {resolution}p - {fps}fps"))

       
        formats.append(("bestaudio", "Áudio - Melhor qualidade"))

        if formats:
            combo_download.clear()
            combo_download.addItem("Escolha o formato", None)  # Adiciona a opção para não escolher nenhum
            for code, description in formats:
                combo_download.addItem(description, code)
            status.setText("Escolha o formato para o download.")
        else:
            status.setText("Nenhum formato encontrado.")
            
    except Exception as e:
        status.setText(f"Erro: {e}")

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

        
        format_code = combo_download.currentData()
        if not format_code:
           
            format_code = "bestvideo+bestaudio/best"
  
        if getattr(sys, 'frozen', False):
            base_path = sys._MEIPASS
        else:
            base_path = os.path.dirname(__file__)
        yt_dlp_path = os.path.join(base_path, "yt-dlp.exe")
        ffmpeg_path = os.path.join(base_path, "ffmpeg.exe")
        ffprobe_path = os.path.join(base_path, "ffprobe.exe")

        if not os.path.exists(yt_dlp_path):
            status.setText("yt-dlp.exe não encontrado!")
            return
        if not os.path.exists(ffmpeg_path) or not os.path.exists(ffprobe_path):
            status.setText("ffmpeg.exe ou ffprobe.exe não encontrados!")
            return

        caminho_video = os.path.join(pasta_video, "%(title)s.%(ext)s")
        caminho_video = caminho_video.replace("\\", "/")

        status.setText("Baixando...")


        subprocess.run([
            yt_dlp_path,
            "--ffmpeg-location", base_path,
            "-o", caminho_video,
            "-f", format_code,
            url
        ])

        status.setText("Download concluído!")
    except Exception as e:
        status.setText(f"Erro: {e}")

app = QApplication([])


app.setStyle("Fusion")
palette = QPalette()
palette.setColor(QPalette.Window, QColor(40, 40, 55)) 
palette.setColor(QPalette.WindowText, Qt.white)
palette.setColor(QPalette.Base, QColor(60, 60, 80))  
palette.setColor(QPalette.AlternateBase, QColor(70, 70, 95))
palette.setColor(QPalette.ToolTipBase, Qt.white)
palette.setColor(QPalette.ToolTipText, Qt.white)
palette.setColor(QPalette.Text, Qt.white)
palette.setColor(QPalette.Button, QColor(90, 90, 120))
palette.setColor(QPalette.ButtonText, Qt.white)
palette.setColor(QPalette.BrightText, Qt.red)
app.setPalette(palette)

font = QFont("Noto Sans", 11) 
app.setFont(font)

w = QWidget()
layout = QVBoxLayout()

link = QLineEdit()
link.setPlaceholderText("Cole a URL do vídeo aqui")
link.setStyleSheet("background-color: #444; color: #fff; padding: 10px; border-radius: 10px; border: 2px solid #555;")
layout.addWidget(link)

button_buscar = QPushButton('Buscar Vídeo')
button_buscar.setStyleSheet("""
    background-color: #6a3e9f;  /* Roxo suave */
    color: white;
    padding: 12px;
    border-radius: 10px;
    font-weight: bold;
    font-size: 14px;
    border: none;
    margin-bottom: 10px;
""")
button_buscar.clicked.connect(buscar_video)
layout.addWidget(button_buscar)

combo_download = QComboBox()
combo_download.setStyleSheet("""
    background-color: #444;
    color: #fff;
    padding: 10px;
    border-radius: 10px;
    border: 2px solid #555;
""")
layout.addWidget(combo_download)

button_download = QPushButton('Baixar')
button_download.setStyleSheet("""
    background-color: #6a3e9f;
    color: white;
    padding: 12px;
    border-radius: 10px;
    font-weight: bold;
    font-size: 14px;
    border: none;
    margin-top: 10px;
""")
button_download.clicked.connect(baixar_video)
layout.addWidget(button_download)


status = QLabel("")
status.setStyleSheet("color: #f56b8b; font-weight: bold; font-size: 14px;")
layout.addWidget(status)

w.setLayout(layout)
w.setWindowTitle("Video Downloader")
w.resize(400, 250)
w.setStyleSheet("background-color: #2e2e3e; padding: 20px; border-radius: 15px;")  # Design arredondado
w.show()

app.exec()

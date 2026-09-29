# YouTube Downloader

Downloader em lote para vídeos públicos do YouTube, usando `yt-dlp`.

## Instalação

Requer Python 3.10 ou superior e Node.js 22 ou superior:

```powershell
python -m pip install -r requirements.txt
```

O Node é usado para resolver os desafios JavaScript atuais do YouTube. Confira
se ele está disponível executando `node --version`.

Para combinar vídeo e áudio separados nas qualidades mais altas, instale também
o [FFmpeg](https://ffmpeg.org/download.html). Sem ele, o programa tenta usar um
arquivo MP4 que já contenha vídeo e áudio.

## Uso

Adicione uma URL por linha em `links.txt` e execute:

```powershell
python downloader.py
```

Comentários iniciados por `#`, linhas vazias e URLs repetidas são ignorados.
Links curtos (`youtu.be`) e links copiados em formato Markdown também são aceitos.

Opções disponíveis:

```powershell
python downloader.py --help
python downloader.py --quality 1080
python downloader.py --input meus-links.txt --output meus-videos
```

Por padrão, os arquivos vão para `downloads/`, com qualidade máxima de 720p. Os
caminhos padrão são relativos à pasta do script, portanto ele pode ser executado
a partir de qualquer diretório.

## Problemas comuns

- **Vídeo indisponível:** o vídeo foi removido, tornado privado, bloqueado por
  região/idade ou a URL está incorreta.
- **FFmpeg não encontrado:** instale o FFmpeg ou mantenha uma qualidade que o
  YouTube ofereça com áudio e vídeo no mesmo arquivo.
- **Falhas após mudanças no YouTube:** atualize o backend com
  `python -m pip install --upgrade yt-dlp`.

Baixe apenas conteúdo para o qual você tenha autorização e respeite os direitos
autorais e os termos aplicáveis.

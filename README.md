# YouTube Downloader

Downloader em lote para vídeos ou apenas o áudio do YouTube, usando `yt-dlp`.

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

### Apenas áudio

Para baixar somente o áudio dos links em `links.txt`:

```powershell
python downloader.py --audio-only
```

O programa seleciona o melhor áudio disponível e mantém o formato original
(geralmente `.webm` ou `.m4a`), sem precisar do FFmpeg. Os arquivos são salvos em
`downloads/`, sem a resolução do vídeo no nome. A opção `--quality` é ignorada
nesse modo.

Para salvar em MP3:

```powershell
python downloader.py --audio-format mp3
```

`--audio-format` já ativa o modo de apenas áudio. Também aceita `m4a`, `opus`,
`wav` e `flac`; a conversão exige FFmpeg. Use `best` para manter o formato
original. O programa procura o FFmpeg no PATH e em pastas locais `ffmpeg-*/bin`.
As opções `--input` e `--output` também funcionam no modo de áudio.

### Extrair áudio de um vídeo local

Se você já tem o vídeo no computador, extraia o áudio sem acessar o YouTube:

```powershell
python downloader.py --local-file "C:\Videos\meu-video.mp4" --audio-format mp3
```

Esse modo exige FFmpeg e preserva o vídeo original. Use `--output minha-pasta`
para escolher a pasta de saída. Arquivos existentes não são sobrescritos.
`--local-file` não pode ser combinado com `--input` e não lê `links.txt`.

Sem `--audio-format`, ou com `best`, a faixa original é copiada para um arquivo
`.mka`, sem recodificação nem perda de qualidade. Os formatos `mp3`, `m4a`,
`opus`, `wav` e `flac` também estão disponíveis.

Baixar o vídeo inteiro antes de extrair o áudio transfere mais dados e também
pode receber HTTP 403. A conversão local funciona a partir de um arquivo que
você já possui.

## Problemas comuns

- **HTTP Error 403: Forbidden:** o YouTube recusou o acesso à mídia. Baixar o
  vídeo inteiro também pode falhar; se você já tem o arquivo, use `--local-file`
  para extrair o áudio localmente.
- **Vídeo indisponível:** o vídeo foi removido, tornado privado, bloqueado por
  região/idade ou a URL está incorreta.
- **FFmpeg não encontrado:** instale o FFmpeg ou mantenha uma qualidade que o
  YouTube ofereça com áudio e vídeo no mesmo arquivo.
- **Falhas após mudanças no YouTube:** atualize o backend com
  `python -m pip install --upgrade yt-dlp`.

Baixe apenas conteúdo para o qual você tenha autorização e respeite os direitos
autorais e os termos aplicáveis.

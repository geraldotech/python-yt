# YouTube Video Downloader - Copilot Instructions

Este é um projeto Python para baixar vídeos do YouTube em 720p com áudio no formato MP4.

## Estrutura do Projeto

- `downloader.py` - Script principal que contém a classe YouTubeDownloader
- `requirements.txt` - Dependências Python (pytube)
- `links.txt` - Arquivo de entrada com URLs do YouTube (um por linha)
- `downloads/` - Pasta de saída para vídeos baixados
- `README.md` - Documentação completa

## Como Usar

1. Instale as dependências: `pip install -r requirements.txt`
2. Edite `links.txt` e adicione URLs do YouTube
3. Execute: `python downloader.py`
4. Vídeos aparecem em `downloads/`

## Pontos-Chave de Código

- Classe `YouTubeDownloader` gerencia downloads
- Busca por streams 720p com áudio (progressive=True, file_extension='mp4')
- Fallback automático para melhor qualidade se 720p não disponível
- Tratamento de erros robusto com PytubeError
- Limpeza de nomes de arquivo com `_sanitize_filename()`

## Customizações Possíveis

- Alterar resolução padrão em `stream.filter(resolution='720p')`
- Mudar pasta de saída passando `output_folder="nome_da_pasta"`
- Adicionar logging mais detalhado
- Integrar com interface gráfica (PyQt, Tkinter)

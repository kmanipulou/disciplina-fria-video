# Instalação no Windows (pipeline 100% local e gratuito)

Pensado para RTX 3060 (12 GB). Tudo roda no seu PC: voz (Qwen3-TTS), sincronia (stable-ts + Whisper),
mixagem (Pedalboard + pyloudnorm) e render (motor em canvas + ffmpeg). Primeira execução baixa ~6 GB de modelos.

## 1. Programas (uma vez)
Abra o **PowerShell** e rode:
```powershell
winget install Python.Python.3.12
winget install OpenJS.NodeJS.LTS
winget install Gyan.FFmpeg
winget install Git.Git
```
Feche e abra o PowerShell de novo. Confira: `python --version`, `node --version`, `ffmpeg -version`, `nvidia-smi`
(o `nvidia-smi` mostra a placa e a versão do driver; atualize o driver NVIDIA se for antigo).

## 2. Ambiente Python do projeto
```powershell
cd C:\disciplina-fria-video
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -U pip
pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu128
pip install -r requirements.txt
npm install
```
- Se o PowerShell bloquear o `Activate.ps1`: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` e tente de novo.
- Confira a GPU: `python -c "import torch; print(torch.cuda.is_available(), torch.cuda.get_device_name(0))"` → `True NVIDIA GeForce RTX 3060`.
- Se o `cu128` não existir mais, use o comando que o [pytorch.org](https://pytorch.org/get-started/locally/) mostra para
  Windows + Pip + CUDA 12.x (o Whisper precisa de CUDA **12**, não 13).
- Aviso `SoX could not be found` ao gerar voz: pode ignorar.

Toda vez que abrir um PowerShell novo: `cd C:\disciplina-fria-video` e `.\.venv\Scripts\Activate.ps1`.

## 3. Criar a voz do canal (uma vez)
```powershell
python src/tts_local.py --referencia
```
Ouça `assets/voz/referencia.wav`. Não gostou? Edite `assets/voz/voz.json` e rode de novo:
- `design_instrucao`: descrição da voz (em inglês funciona melhor), ex.: mais grave, mais lenta;
- `semente`: troque o número para sortear outra voz com a mesma descrição.

Quer usar **a sua própria voz**? Grave 10-20 s sem ruído em `assets/voz/referencia.wav`, coloque em
`referencia_texto` exatamente o que você falou e mude `modo` para `"clone"`.
Use só a sua voz ou uma voz criada pela descrição; não clone vozes de terceiros nem da ElevenLabs.

Teste rápido de uma frase: `python src/tts_local.py --frase "Motivação é para amador."` → `assets/voz/teste.wav`.

## 4. Fazer um vídeo
```powershell
python src/pipeline.py output/<projeto> --gpu
```
1. gera `assets/audio/<projeto>.wav` com a voz do canal (pula se já existir; `--nova-voz` refaz);
2. grava `words.json` (sincronia palavra a palavra);
3. se não houver `cues.json`, para aqui: peça ao Claude o `cues.json` e rode o mesmo comando de novo;
4. renderiza `render.mp4`, `preview.jpg` e `qa.md` (checagem automática).

Voz da ElevenLabs em vez da local: `python src/pipeline.py output/<projeto> --audio "assets/audio/<arquivo>.mp3" --gpu`.

Ajustes em `assets/voz/voz.json`: `ritmo` (1.05 = 5% mais rápido, para caber em 65-78 s), `pausa_curta`,
`pausa_longa`, `entre_frases` (segundos de silêncio).

## Problemas comuns
| erro | solução |
|---|---|
| `cudnn_ops64_9.dll` / `cublas64_12.dll` não encontrado | reinstale o torch com `cu128` (passo 2). Paliativo: `$env:WHISPER_DEVICE="cpu"` |
| `CUDA out of memory` na voz | feche jogos/navegador; em `voz.json` use `"lote": 2` ou `"tamanho": "0.6B"` |
| `nenhum Edge/Chrome encontrado` | instale o Chrome ou defina `$env:CHROME="C:\caminho\chrome.exe"` |
| `h264_nvenc` falhou | rode sem `--gpu` (codifica no processador) |
| QA: duração fora de 65-78 s | ajuste `ritmo` no `voz.json` e rode com `--nova-voz` |

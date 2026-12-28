# Primeiro protótipo local do AI Media Studio

Gera um vídeo vertical a partir de roteiro JSON: cores, textos, ilustrações vetoriais,
logo, narração local opcional, legendas visíveis e arquivo SRT. Sem rede ou publicação.
O status aceito é `draft`; nenhum artefato é aprovado/publicado automaticamente.

## Núcleo escolhido para este incremento

- Python 3.12 + Pillow 12.3.0 já disponíveis, sem instalação nesta tarefa.
- FFmpeg/FFprobe 9.1 já disponíveis; duas threads de encoding, um job sequencial.
- Windows SAPI/Microsoft Maria pt-BR já instalada, somente para voz genérica experimental.
- Não utiliza Remotion runtime, pacotes de skills upstream, ElevenLabs, modelos de voz,
  GPU remota, Colab, contas sociais ou APIs do MEI Sem Erros.

Remotion permanece candidato a um próximo adaptador. Foram revisados licença e script
`prepare` do monorepo; nada foi copiado/instalado dele. O primeiro vídeo usa os recursos
existentes para validar roteiro, montagem e entrega sem desbloquear essa dependência.
Não há contrato financeiro, provisionamento ou hook nessa implementação.

## Gerar localmente

Exemplo no PowerShell, a partir da raiz do repositório. Use diretórios de saída novos,
fora do repositório público. O programa recusa sobrescrever diretórios existentes.
Não há fallback automático de instalação ou de provedor de voz.

```powershell
./studio/local_narration.ps1 -ProjectFile ./studio/examples/mei-intro.json -OutputDirectory ../meu-audio-local
python ./studio/render.py --project ./studio/examples/mei-intro.json --output ../meu-video-local --logo ./studio/assets/mei-logo.png --font C:/Windows/Fonts/segoeui.ttf --font-bold C:/Windows/Fonts/segoeuib.ttf --audio-dir ../meu-audio-local
```

Para revisar só o storyboard, omita `--audio-dir` e acrescente `--stills-only`.
O JSON aceita 1–12 cenas do template revisado, 1080×1920, 24 fps e limite de 120 segundos.
São aceitos WAV mono/16-bit PCM nas taxas revisadas. A duração da cena acompanha a fala,
com pequena folga; nenhuma fala é truncada para forçar um vídeo de exatamente 30 segundos.

O SAPI grava diretamente em WAV, não usa microfone nem alto-falantes. Não é voz do titular.
A disponibilidade/qualidade varia conforme Windows. A redistribuição de vozes/fontes e
a autorização comercial para uma futura distribuição do produto não estão homologadas.

## Saída

- `mei-sem-erros-experimental.mp4`: H.264/AAC, yuv420p e faststart.
- `storyboard.jpg` e `scene-*.png`: revisão visual.
- `captions.srt`: legenda externa; o MP4 já contém legendas visíveis.
- `narration.wav`: voz sintética genérica, sem música.
- `manifest.json`: hashes, duração, formato e `publication_allowed: false`.

As ilustrações não são capturas do aplicativo. O exemplo de entradas/saídas é fictício;
o saldo não é promessa de lucro. Preços, elegibilidade e prazo de teste não são fixados.
Todo vídeo tem identificação de prévia experimental não publicada.

## Testes e segurança

```powershell
python -m unittest discover -s studio/tests -v
```

Contrato, valores em centavos, modo rascunho, domínio somente para exibição, limites,
formatos de áudio e preservação da fala são testados. Entradas externas não são baixadas,
comandos usam lista de argumentos sem shell e fontes/FFmpeg precisam existir localmente.
Não há integração com credenciais, clientes, pagamento, banco ou produção.

Saídas e gravações ficam fora do Git. `.gitignore` impede inclusão acidental dos formatos
usuais de mídia, modelos e credenciais; não substitui revisão de arquivos antes de push.

## Reversão

Não houve instalação, configuração global, migração, merge ou deploy. O protótipo está
em branch isolada. Para deixar de usá-lo, encerre o comando local e não utilize a branch.
Preserve as evidências; não exclua diretórios de outras tarefas. O site TikTok da main
e os serviços do MEI Sem Erros não dependem deste protótipo.

# AI Media Studio — auditoria incremental de retomada

Data: 28/12/2026. Repositório único: `cleitonfo2011/muse-youtube-tiktok-mcp`.
Base inspecionada: `65e0f61490432f664e4ded9a67f0f9d6a95e8f10`.
Branch local de documentação: `docs/ai-media-studio-audit`.

## Estado recuperado

Conversa de origem: “Usar skills audiovisuais”, ID `6b323737-0450-83b2-9a99-03ff7959615b`.
O último registro informa falha de consulta da automação (404), sem execução contínua comprovada.
A origem contém planejamento e triagem, não um motor audiovisual implementado ou homologado.
Esta execução não cria nem reativa automações de fundo.

O usuário confirmou este mesmo repositório. Não é necessário criar outro repositório ou SaaS agora.
A raiz contém `index.html`, documentos e arquivos de verificação TikTok, preservados integralmente.
O workflow existente é um placeholder com echo; não comprova testes do produto.
Não há motor de renderização nem servidor MCP na árvore remota inspecionada.
Foi localizado um pacote MCP local anterior, preparado em outra tarefa, com ferramentas YouTube/TikTok.
Esse pacote não foi executado, instalado, enviado ao Git ou considerado homologado nesta auditoria.

## Escopo e limites das evidências

- 18/18 candidatos localizados por API GitHub; mais 3 dependências/candidatos adicionais registrados.
- Commit exato, metadados, arquivos de licença/README/manifests da raiz recuperados sem execução.
- Revisão estática direcionada dos manifests; nenhuma instalação de dependências, hooks ou MCPs.
- Não houve análise exaustiva do código, scanner de vulnerabilidades de dependências resolvidas,
  análise de todos os assets ou validação de pesos de modelos. Metadados não certificam segurança.
- Não houve chamadas de IA, clonagem, envio de gravações ou publicação em redes sociais.
- Nenhuma alteração de app, Supabase, Vercel, pagamentos ou campanhas.

## Inventário das 18 ferramentas

Licenças abaixo refletem metadados e arquivos encontrados; a autorização de uso de cada asset,
modelo e dependência deve ser verificada separadamente antes de incorporar código.
SHAs completos e arquivos consultados: `INVENTARIO-FONTES.json`.

| Ferramenta | Commit | Licença declarada | Decisão para o primeiro incremento |
| --- | --- | --- | --- |
| [reanimate](https://github.com/NiazMorshed2007/reanimate) | `3f7a55a2986a` | MIT | Experimental: Windows não homologado pelo mantenedor; primeiro uso baixa binários |
| [motion-design-skill](https://github.com/LottieFiles/motion-design-skill) | `d77a9fc8cb37` | MIT | Núcleo: consultar instruções; revisar arquivos selecionados antes de adaptar |
| [mg-styles-15](https://github.com/Vincentwei1021/mg-styles-15) | `e57d80ae94a0` | MIT | Opcional; não necessário ao MVP; runtime não homologado |
| [huashu-art-motion](https://github.com/alchaincyf/huashu-art-motion) | `c55891be984a` | MIT | Referência: exceção de dados Arphic; não copiar pacote integral |
| [anidoodle](https://github.com/alexgreensh/anidoodle) | `4c782c89199e` | Apache-2.0 | Opcional; não necessário ao MVP; runtime não homologado |
| [Manim](https://github.com/ManimCommunity/manim) | `90884b4ebbd8` | MIT | Opcional posterior para cálculos e gráficos |
| [blender-skills](https://github.com/EL4CTEO/blender-skills) | `d26a1324ab74` | MIT | Opcional; não necessário ao MVP; runtime não homologado |
| [three.quarks](https://github.com/Alchemist0823/three.quarks) | `9d0445c5949c` | MIT | Opcional; não necessário ao MVP; runtime não homologado |
| [react-postprocessing](https://github.com/pmndrs/react-postprocessing) | `a895c5455475` | MIT | Opcional; não necessário ao MVP; runtime não homologado |
| [Tweakpane](https://github.com/cocopon/tweakpane) | `50a18c3dba67` | MIT | Opcional; não necessário ao MVP; runtime não homologado |
| [EffectCraft](https://github.com/storytold/effectcraft) | `abfcc7cae8fd` | Apache-2.0 | Opcional; não necessário ao MVP; runtime não homologado |
| [cinetic](https://github.com/Leonxlnx/cinetic) | `07e41b240ad4` | MIT | Referência posterior; não incorporar catálogo sonoro sem licença individual |
| [motionmaxxing](https://github.com/Tejashmakwana/motionmaxxing) | `8c8ec0f2a6f6` | Apache-2.0 | Referência: ElevenLabs opcional exige credencial; nenhum serviço habilitado |
| [Openverse](https://github.com/WordPress/openverse) | `a361cd4671a5` | MIT | Busca opcional; licença de cada mídia é independente do software |
| [librosa](https://github.com/librosa/librosa) | `052e15f59e85` | ISC | Opcional; desnecessário para primeiro vídeo silencioso/com narração fornecida |
| [WhisperX](https://github.com/m-bain/whisperX) | `46a4714dd56f` | BSD-2-Clause | Adiar runtime pesado; testar legendas a partir de SRT autorizado primeiro |
| [Remotion Skills](https://github.com/remotion-dev/skills) | `f5a5c35113cc` | Não determinada | Núcleo candidato: licença upstream ainda não determinada na raiz; não instalar pacote |
| [FFmpeg](https://github.com/FFmpeg/FFmpeg) | `b53521f12b09` | LGPL/GPL conforme build; NOASSERTION no detector | Núcleo: binário existente; teste sintético aprovado; registrar configuração GPL |

## Achados comprovados e decisões

1. **Remotion runtime:** licença própria, não MIT. A FAQ admite uso gratuito por pessoa física
   e equipes elegíveis de até três pessoas. Confirmar enquadramento e versão antes da instalação.
   O script `prepare` do monorepo executa `git config core.hooksPath .githooks`.
   Não executar instalação na raiz desse monorepo; revisar pacotes distribuídos e lifecycle scripts.
   Fonte: https://www.remotion.dev/docs/license/faq e package.json no commit inventariado.
2. **Remotion Skills:** não foi encontrado arquivo LICENSE na raiz consultada e o detector não
   retornou SPDX. Isso não prova ausência de licença em subdiretórios; sua redistribuição/instalação
   permanece pendente de verificação direcionada. A skill ECC já disponível foi somente lida.
3. **FFmpeg:** o binário local é 9.1, com `--enable-gpl --enable-version3 --enable-static`.
   Não classificá-lo como build LGPL simples. Seu uso interno não resolve por si a licença de uma
   futura distribuição de binários, fontes, codecs ou produto SaaS.
   Fonte: https://ffmpeg.org/legal.html e saída local de `ffmpeg -version`.
4. **Huashu:** README declara exceção Arphic para dados específicos. **Cinetic:** som tem termos
   individuais. **Openverse:** licença MIT do software não licencia todas as mídias encontradas.
   Não baixar ou incorporar mídias em lote por inferência da licença da ferramenta.
5. **Motionmaxxing:** voz/efeitos/música via ElevenLabs são opcionais e exigem chave. Não habilitados.
6. **Chatterbox:** README informa pesquisa descontinuada desde agosto de 2026, embora o flag GitHub
   `archived` esteja falso. Há referência a pacote pt-BR, mas sotaque, qualidade, pesos e desempenho
   não foram homologados. Não selecioná-lo como dependência única da operação comercial.
7. **MuseTalk:** código MIT e avisos de modelos terceiros; direitos sobre checkpoints/datasets
   não ficam automaticamente cobertos. GPU e integração de avatar permanecem experimentais.
   Fonte: https://github.com/TMElyralab/MuseTalk/issues/428 e NOTICE inventariado.

## Recursos e teste local efetivo

Equipamento consultado: Intel i3-1215U (6 núcleos/8 processadores lógicos), 7,70 GiB RAM
reportados e Intel UHD Graphics. Não há GPU CUDA identificada pela consulta realizada.
Ferramentas existentes: Node v24.18.0, Python 3.12.10, FFmpeg/FFprobe 9.1.

Teste isolado sem áudio, rede ou assets externos: padrão sintético de 3 segundos, H.264,
1080×1920, 24 fps, yuv420p, duas threads, preset ultrafast, CRF 28.
Tempo de processo: **0.549 s**. Arquivo: **3627703 bytes**.
SHA-256: `32870ab5cc11310bb0d22acd3b0a5b11b1e5e78bb41bc3f2ff5c0012f7eb2de2`.

FFprobe confirmou resolução, duração, codec e ausência de faixa de áudio. Teste aprovado.
Isso não é benchmark de Remotion, avatar, voz, montagem de 30 segundos ou carga sustentada.
Não extrapolar custo/latência mensal a partir desse teste. Nenhum arquivo de vídeo foi adicionado ao Git.

## Oito canais: alcance comprovado e pendências

| Destino | Caminho inicial | Pendência |
| --- | --- | --- |
| Instagram | Publicação assistida; API candidata para conta profissional | OAuth, permissões e fluxo real ainda não homologados |
| Facebook Página | API oficial candidata | Token de Página, permissões e conta do usuário não consultados |
| Facebook pessoal | Assistido | Não prometer automação; confirmar suporte oficial para o caso exato |
| YouTube | Reaproveitar adaptador MCP local após revisão | OAuth, visibilidade, consentimento e upload privado de homologação |
| TikTok | Assistido inicialmente | Direct Post exige conformidade/auditoria; utilitário só para contas próprias conflita com Intended Use |
| Kwai | Assistido | Plataforma consultada anunciou encerramento; não presumir endpoint alternativo autorizado |
| WhatsApp Business — Canal | Assistido | API oficial de publicação no canal ainda não verificada para esta conta |
| WhatsApp Messenger — Canal | Assistido | Não confundir Cloud API de mensagens com publicação em canais |

Fontes consultadas (28/12/2026):
- https://developers.google.com/youtube/v3/docs/videos/insert
- https://developers.tiktok.com/docs/en/content-sharing-guidelines
- https://developers.facebook.com/docs/graph-api/reference/page/videos/
- https://cp.kwai.com/

Não houve autenticação nas contas sociais, expansão de escopos ou envio de conteúdo.
Não assumir que aprovação de roteiros substitui consentimento/permissões exigidos na publicação.

## Arquitetura mínima proposta, ainda não implementada

Manter integrações públicas existentes e futuras pastas do Studio no mesmo repositório,
com separação de módulos. Não modificar a raiz de verificação TikTok para hospedar o painel.

1. **Entrada local:** briefing, roteiro versionado, identidade visual configurável e assets com
   origem/licença; nenhuma consulta ao banco/credenciais do MEI Sem Erros.
2. **Aprovação:** hash do roteiro e dos assets compõem o manifesto da renderização. Alteração
   posterior invalida aprovação; publicar é uma autorização distinta e desativada por padrão.
3. **Produção:** template determinístico React/Remotion após licença/scripts revisados; FFmpeg
   existente para montagem/exportação; concorrência inicial de um job, sem daemon/agendamento.
4. **Áudio:** primeiro aceitar gravação autorizada e legendas SRT. Clonagem e voz sintética são
   módulos futuros, sem envio de dados pessoais para provedores até autorização específica.
5. **Saída:** MP4 vertical, capa, legenda e relatório de QA; distribuição começa assistida.
6. **Integração MCP:** reaproveitar pacote anterior somente após revisar API, autenticação,
   limites, retry/idempotência, armazenamento de refresh tokens e confirmação de publicação.

Usar `useCurrentFrame`/`useVideoConfig` para animações; evitar CSS animations/transitions na
renderização por frames. Skill consultada: ECC `remotion-video-creation`, regra `animations.md`.
Não criar Supabase/Vercel/Render adicionais para este primeiro incremento.
Não incorporar música de terceiros sem material fornecido/autorizado e direitos compatíveis.

## Próximos três incrementos e portões

1. Concluir revisão direcionada dos arquivos necessários do núcleo escolhido e sua licença,
   lifecycle scripts e dependências fixadas. Sem instalar as 18 ferramentas simultaneamente.
2. Preparar o menor template local de 30 s e contratos de briefing/aprovação, com conteúdo
   fictício, legendas SRT e sem conexões sociais. Exige autorização de implementação/instalação
   além da auditoria atualmente retomada. Reutilizar identidade oficial com assets autorizados.
3. Homologar qualidade/tempo/recursos do vídeo e, separadamente, integração MCP em ambiente de
   teste. Avatar e voz dependem de material do titular e revisão dos modelos exatos.

## Parecer

**APTO para planejar uma prova de conceito local incremental. NÃO APTO para instalar todas
as ferramentas, operar clone comercial ou publicar automaticamente nos oito canais.**
Nenhuma alegação de segurança integral, qualidade audiovisual ou custo mensal zero garantido.
Custo adicional contratado nesta execução: zero. Licenças/quotas elegíveis, processamento,
armazenamento e limites de canais serão confirmados no incremento correspondente.

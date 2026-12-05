---
name: criador-video
description: Planeje, crie, anime, edite e prepare vídeos em português usando o estúdio LCA, incluindo roteiros, storyboards, motion graphics em Remotion, edição, narração e exportação. Use quando o usuário pedir um vídeo, Reels, Shorts, anúncio, animação, lyric video, cortes, legendas ou edição de mídia.
---

# LCA — estúdio de vídeo no Codex

Use os recursos do repositório LCA para conduzir o vídeo do briefing ao arquivo final. Nesta cópia, este arquivo fica em `.agents/skills/criador-video/SKILL.md`; a raiz do projeto é três níveis acima. Trate a raiz como `SKILL_DIR`, onde ficam o manual principal `SKILL.md`, `scripts/`, `references/`, `templates/`, `config/` e `memoria/`.

## Começo de cada produção

1. Confirme que está na raiz do LCA e consulte `SKILL.md` e as referências ligadas ao pedido. Para localizar procedimentos sem carregar o manual inteiro, pesquise nele o nome do recurso, script ou assunto pedido.
2. Antes de produzir vídeo novo, leia os arquivos de memória existentes em `memoria/` e rode `python scripts/chaves.py status --json`. Resuma quais caminhos estão disponíveis, quais dependem de serviço externo e se algum pode cobrar.
3. Faça a entrevista de briefing, incluindo formato, público, objetivo, duração, estilo e orçamento. Siga `references/entrevista.md` e o fluxo de aprovação de `scripts/briefing.py`. Não comece geração ou chamadas pagas antes do briefing aprovado.
4. Mostre roteiro e storyboard e aguarde aprovação nos pontos de conferência descritos no manual principal.
5. Use os scripts existentes para executar o trabalho. Confira `python scripts/NOME.py --help` e o manual antes de passar argumentos; não invente comandos nem sinalizadores.
6. Inspecione continuidade, áudio, legendas e render final conforme o roteiro e o contrato de cada tomada. Entregue o vídeo e os materiais de publicação que o usuário pediu. Atualize a memória do projeto apenas com fatos e resultados confirmados.

## Escolha de animação

- Para tipografia animada, formas, ícones, diagramas, transições, legendas e visualizer/lyric video, prefira os templates Remotion e os recursos de motion graphics do LCA. Veja `templates/remotion-motion/` e procure no manual por `motion`, `Remotion` ou `karaoke`.
- Para atuação natural, personagens realistas e cenas cinematográficas, escolha um provedor de vídeo compatível com o catálogo local. Explique preço e licença antes do uso e respeite o orçamento aprovado.
- Não apresente zoom ou movimento de câmera como se fosse atuação gerada. Se um plano exige movimento de personagem, confira se o clipe mostra a ação descrita.
- Um render 4K é possível se o template, os ativos, o ambiente e a memória disponíveis comportarem a resolução; confirme essas condições antes de prometer prazo ou qualidade.

## Segurança e custos

- Nunca peça, repita, registre ou escreva chaves de API no chat, em logs ou em arquivos. Nunca rode `scripts/configurar.py` pelo usuário; ele deve configurar as chaves em seu próprio terminal. Se uma chave for colada no chat, oriente a revogá-la e gerar outra.
- Não faça chamada paga sem orçamento e autorização explícitos para o custo. Uma autorização para criar o vídeo não autoriza gasto ilimitado.
- Quando uma função, chave, dependência ou ferramenta não estiver disponível, diga isso e siga pela alternativa gratuita ou entregue roteiro, prompts e storyboard prontos.
- Não afirme que um vídeo foi renderizado, que um arquivo foi visto, ou que uma chamada funcionou sem evidência do ambiente.

## Limites do ambiente

- Em Codex com o checkout local aberto e terminal disponível, execute scripts e renders no repositório do usuário.
- Se houver apenas acesso ao GitHub ou conversa sem shell/arquivos locais, use o conteúdo do repositório para planejar e escrever prompts; explique que a execução e o MP4 precisam ser feitos num ambiente local com Python, ffmpeg, Node.js e dependências do template instalados.
- Trabalhe como um único Diretor Geral. Os arquivos `agentes/estudio-*.md` podem servir como checklists; não use sintaxe ou ferramentas exclusivas do Claude Code nem presuma que os agentes do Claude estão instalados. Não rode `scripts/instalar_agentes.py` no Codex: esse instalador grava no perfil do Claude.
- No manual principal, referências a Claude, visão nativa do Claude ou Watch MCP descrevem capacidades daquele ambiente. Use apenas ferramentas de visão e execução realmente disponíveis na sessão atual. Se não puder inspecionar uma imagem, clipe ou áudio, marque a verificação como `nao_verificado`; não aprove uma tomada por inferência nem afirme que assistiu ao vídeo.

Para o fluxo completo, as regras específicas e os comandos atuais, consulte o `SKILL.md` da raiz e as referências relevantes antes de cada etapa.

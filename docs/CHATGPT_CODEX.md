# Usar o LCA com ChatGPT via Codex

O LCA agora inclui uma skill de repositório em `.agents/skills/criador-video/SKILL.md`, no formato usado pelo Codex. Ela direciona o Codex aos procedimentos, scripts, templates e controles de custo que já existem no projeto.

## Caminho para produzir o vídeo

A geração e a edição acontecem no ambiente que tem acesso ao checkout e ao terminal. O caminho mais completo é abrir a pasta local do LCA no Codex (desktop ou outro ambiente Codex com execução de comandos).

1. Clone o repositório, caso ainda não tenha uma cópia local:
   ```bash
   git clone https://github.com/albifrancosta/LCA.git
   cd LCA
   ```
2. Abra a pasta `LCA` no Codex. A skill fica em `.agents/skills/criador-video/SKILL.md`; peça, por exemplo:
   ```
   @criador-video faça um Reels vertical de 30 segundos apresentando minha empresa
   ```
3. Instale os requisitos descritos no README principal: Python 3.11+, ffmpeg e Node.js 18+. Instale também as dependências do projeto/template que será usado.
4. No terminal do projeto, rode `python scripts/chaves.py status` para ver quais recursos já estão disponíveis. Configure qualquer chave somente no seu terminal usando o procedimento do README; nunca a cole no chat.
5. Siga a entrevista e os pontos de aprovação do LCA. A skill do Codex preserva o briefing obrigatório, a aprovação antes de gastos e a conferência da montagem.

Se o LCA já estiver instalado para Claude Code, você pode abrir esse mesmo checkout no Codex; não precisa manter duas cópias do código. A instalação dos agentes do Claude é opcional. No Codex, o Diretor usa os scripts do LCA e os arquivos de departamento como referências, sem depender dos agentes do Claude.

## O que funciona em cada experiência

- **Codex com acesso local ao repositório e terminal:** pode ler os arquivos, executar scripts, usar os recursos instalados e renderizar. O resultado depende das dependências, das chaves configuradas e da aprovação de custos.
- **ChatGPT com o conector do GitHub:** pode consultar arquivos e orientar mudanças no código. O conector sozinho não executa os scripts locais do LCA nem renderiza um MP4.
- **Skill instalada na interface do ChatGPT:** a disponibilidade de Skills varia conforme plano, workspace e produto. Mesmo quando a Skill está habilitada, a produção completa depende de acesso aos arquivos, ferramentas e dependências necessários.

## Animações mostradas nos exemplos

O LCA já usa Remotion para montagem e motion graphics e mantém um template de motion graphics em `templates/remotion-motion/`. As ideias dos exemplos podem ser adicionadas gradualmente:

- estilos de motion graphics e clipes demonstrativos de 10 segundos podem ser feitos como composições e presets Remotion;
- emoções de personagem podem virar poses e expressões num rig 2D/3D; atuação humana realista depende de um provedor de geração de vídeo;
- videoclipes com letra sincronizada podem ser montados em Remotion, inclusive em 4K se o ambiente e os ativos suportarem o render;
- estilos cinematográficos e prompts podem ser organizados como catálogo e guias. A imagem em movimento realista depende de vídeo fornecido pelo usuário ou de um modelo/provedor externo;
- coleções de prompts e casos de terceiros só devem ser incorporadas depois de conferir a licença e atribuir a fonte. O LCA pode ter uma biblioteca original de prompts sem copiar coleções protegidas.

Para cada novo modo, o fluxo precisa conectar roteiro/briefing, composição ou prompt, render, conferência de qualidade, custo e aprovação. Remotion resolve animação gráfica por código; não substitui, por si só, a geração de atuação cinematográfica realista.

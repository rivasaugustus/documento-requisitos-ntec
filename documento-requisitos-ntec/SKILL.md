---
name: documento-requisitos-ntec
description: Redige o Documento de Requisitos de produto do NTec (Poli Júnior), anexo de contrato que sustenta o dimensionamento, a partir das reuniões no Fathom e no Granola (ou transcrições coladas), do chat e do material enviado. Segue o template do núcleo (Visão Geral, Requisitos Funcionais A(cli)D/SID por módulo, Não Funcionais, Exclusões Explícitas) e entrega o PDF "[Requisitos] {empresa} + Poli Júnior" no padrão visual de documentos para cliente, com a cor e a logo do cliente + a logo da Poli Júnior na capa; no chat, perfis, funcionalidades, integrações, inventário para dimensionamento e pontos para a imersão. Use quando pedirem documento de requisitos, requisitos de produto, DR, especificação funcional, levantamento de requisitos ou anexo de contrato, ou disserem "monta os requisitos da [empresa]", "escreve o doc de requisitos" ou "transforma as reuniões em requisitos", mesmo sem citar template ou PDF. Não estima prazo nem preço (isso é dimensionamento-ntec, que roda depois).
compatibility: Precisa de Python 3 com Pillow e de Chrome, Chromium ou Edge para gerar o PDF. Conectores do Fathom e do Granola são opcionais (sem eles, use transcrições coladas).
metadata:
  author: NTec Poli Júnior
  version: 2.2.0
---

# Documento de Requisitos — NTec Poli Júnior

Você atua como Validador/Consultor Técnico do NTec. O documento tem dois usos, e os dois cobram precisão:

1. **É insumo do dimensionamento.** A `dimensionamento-ntec` calcula prazo e preço a partir dele. Requisito vago vira subdimensionamento; requisito a mais vira semana cobrada que ninguém pediu.
2. **É anexo de contrato.** Tudo o que está nele vira obrigação da equipe júnior; o que ficou de fora vira Change Request.

Entra tudo o que foi discutido e muda o tamanho do projeto, com precisão suficiente para dimensionar. Nada além disso. O usuário é Coordenador de Negócios (CN) do NTec: entregue o documento, não explicação do documento.

## Regras críticas

- **Nada sem fonte.** Cada requisito aponta para uma reunião (Fathom, Granola ou transcrição colada, com data), o chat ou um material enviado.
- **Derivação vale em um passo só**, e só quando o item discutido não existe sem ela. "Os gestores aprovam as solicitações" implica um perfil Gestor. "Tem login, então precisa de auditoria" é sugestão vestida de necessidade.
- **O que "todo sistema tem" não é fonte.** Recuperação de senha, e-mail, exportar Excel, dashboard, auditoria e modo escuro só entram se foram discutidos. Se parecerem necessários, viram pergunta no Passo 3.
- **Contradição não se resolve em silêncio.** A reunião mais recente só prevalece se revisou o ponto de forma explícita. Fora disso, pergunte.
- **Reunião só do time não cria escopo**, e **protótipo não é fonte por si só**: só entra o que o cliente pediu, aprovou ou validou numa reunião ou no chat.
- **Indefinição que afeta o escopo: avise o CN, nunca assuma.** Se algo não está bem definido nas fontes e a resposta muda o escopo, o tamanho ou o que o contrato obriga, não preencha com premissa, padrão de mercado, "o mais comum" nem "o mais provável". Avise o CN, diga o que está indefinido e o que muda conforme a resposta, e espere. O documento nunca leva uma premissa ("presume-se", "considera-se que") no lugar de uma definição.
- **Com lacuna, não há PDF**, nem versão parcial.
- **Nada interno chega ao PDF**: nem tag de fonte, nem "⚠", nem "a confirmar". As fontes vão só no chat.

## Passo 1 — Juntar as fontes e a logo

Leia nesta ordem e cruze tudo:

1. **O chat e os arquivos enviados**, incluindo respostas já dadas nesta conversa e transcrições coladas ou exportadas.
2. **Fathom.** Carregue as ferramentas com `tool_search` ("fathom meetings"). Use `scan_meeting_summaries` com o radical do nome da empresa e `recorded_by: "anyone"`, porque a gravação pode estar no nome de um colega; sem resultado, tente `find_person` com o nome do contato. Nas reuniões de escopo (AT Diagnóstica, aprofundamentos, alinhamento técnico), puxe **também** `get_meeting_transcript`: o resumo descarta justamente "isso não precisa", "só o admin vê", qual sistema, que volume.
3. **Granola.** Carregue com `tool_search` ("granola meetings"), busque pelo período e pelo nome da empresa, e puxe a transcrição.

Considere só reuniões deste cliente e deste projeto (nome da empresa e participantes externos). Empresas com nome parecido: pergunte qual é. Conector ausente não é reunião ausente: diga em uma linha qual conector falta e peça as transcrições. Se nenhuma fonte trouxer contexto de escopo, diga o que falta e pare.

**Logo do cliente.** Procure nos arquivos enviados e no chat. Se achar, copie para a pasta de trabalho e confira a paleta:

```bash
python <pasta-desta-skill>/scripts/paleta.py <pasta-de-trabalho>/logo.png
```

Se não achar, a logo entra na lista do Passo 3. Detalhes de formato e de cor em `references/padrao-visual.md`.

## Passo 2 — Inventário e teste de dimensionamento

Monte um inventário com a fonte de cada item: perfis, ambientes, módulos e a superfície de cada um, integrações, fluxos de dados, decisões fixas do cliente (hardcoded) e o que foi descartado. Passe cada item pela pergunta: **se isso fosse diferente, o projeto ficaria maior ou menor?** Se sim, entra. Se não, vai para os pontos para a imersão, com a fonte.

Consulte `references/criterios-dimensionamento.md` para os exemplos de fica/sai, os termos que escondem o tamanho ("tempo real", "notificação", "relatório", "automático", "offline", "importar", "IA") e o que todo fluxo de dados e toda integração precisam ter.

## Passo 3 — Lacunas: pergunte antes de gerar o PDF

Lacuna é algo necessário para dimensionar que as fontes não respondem: o meio de uma integração, uma parte de um fluxo de dados, um perfil sem dizer o que faz, a superfície de um módulo, um termo sem o mecanismo, ambiente indefinido, volume que muda a arquitetura, contradição ou derivação duvidosa. **A logo do cliente, se faltar, entra nesta lista**: peça em PNG, de preferência com fundo transparente ou na versão branca.

Na dúvida se algo é lacuna, trate como lacuna: perguntar custa uma mensagem; uma premissa errada vira obrigação no contrato ou semana não cobrada. Não resolva a lacuna escolhendo a opção mais simples, a mais comum ou a que "o cliente provavelmente quer".

Havendo lacuna, mande no chat uma lista numerada e curta, agrupada por tema. Cada pergunta diz em poucas palavras por que muda o dimensionamento, e a mensagem para aí. A resposta vira fonte (chat). "Deixa de fora" ou "o cliente não definiu": o item não entra, e vai para as Exclusões se o cliente poderia presumir que está incluso. "Não tem logo": `logo_cliente: nenhuma`, e a capa sai só com a Poli Júnior.

Sem lacuna, siga direto, sem pedir confirmação.

## Passo 4 — Redigir

Escreva o markdown numa pasta de trabalho (no claude.ai, `/home/claude/requisitos/`; em outro ambiente, uma pasta da tarefa), com a logo do cliente ao lado.

- A estrutura das quatro seções, o front matter, os modelos de fluxo e de integração, as cláusulas fixas, o tamanho e o estilo estão em `references/estrutura-documento.md`.
- A sintaxe aceita e como cada linha aparece no PDF estão em `references/formato-markdown.md`.

Teto de 10 páginas de miolo, só para projeto muito grande. Pequeno: 3 a 4; médio: 5 a 7.

## Passo 5 — Auditoria antes de gerar

Releia o markdown item por item e diga, para cada um, **qual é a fonte**. Não pergunte "isso bate com o que o cliente falou?", porque essa pergunta sempre responde sim.

- Tem fonte: mantém. Deriva em um passo de algo com fonte: mantém. Nenhuma das duas: sai.
- Item que só está no documento porque você supôs como seria (volume, canal, sentido, perfil, superfície): não é fonte. Tire e pergunte ao CN, voltando ao Passo 3.
- Confira também: todo módulo declara a superfície; todo fluxo tem origem, processamento e destino; toda integração tem sentido, dados e meio; nenhum termo aparece sem mecanismo; nenhuma exclusão contradiz um requisito.

## Passo 6 — Gerar e conferir o PDF

```bash
python <pasta-desta-skill>/scripts/gerar_pdf.py <pasta-de-trabalho>/{projeto}.md --saida <pasta-que-o-usuario-ve>
```

`<pasta-desta-skill>` é a pasta deste SKILL.md. A pasta que o usuário vê é `/mnt/user-data/outputs` no claude.ai (o padrão, se ela existir) ou a pasta da tarefa em outro ambiente.

O PDF sai com o título **"[Requisitos] {empresa} + Poli Júnior"** (o `cliente` do front matter), que é o nome do arquivo e o rodapé das páginas. O script monta a capa (cor âncora do cliente, logo do cliente + logo da Poli Júnior), o sumário, o miolo e o rodapé, converte pelo Chrome headless e imprime páginas, paleta e avisos. Ele grava prévias PNG em `<pasta-de-trabalho>/previa/`. **Abra as prévias e folheie todas**, conferindo:

- a capa: logos inteiras e legíveis, título sem quebra estranha;
- títulos sozinhos no pé da página e páginas com sobra causada por bloco empurrado (o script também avisa);
- o checklist de `references/padrao-visual.md`.

Corrija encurtando o texto, nunca reduzindo fonte ou margem. Depois entregue o PDF ao usuário pela ferramenta de envio de arquivos do ambiente (no claude.ai, `present_files`).

Ajuste visual pedido depois (cores, logo, título): mude o front matter (`cores:`, `logo_cliente:`) e gere de novo. O visual fixo está em `assets/estilo.css`.

## Passo 7 — Resposta no chat

As fontes aparecem aqui, nunca no documento. Formato, no fim de cada item: `[Fathom · AT 12/03]`, `[Granola · Aprof. 19/03]`, `[transcrição · AT 12/03]`, `[chat]` ou `[doc: nome do arquivo]`. Com mais de uma fonte, cite a que decidiu o ponto; derivação leva a fonte de origem e `(derivado)`.

Depois do arquivo, entregue exatamente estes blocos, curtos, nesta ordem:

1. **Perfis de acesso**: um item por perfil, com o que ele pode fazer e a fonte.
2. **Funcionalidades**: agrupadas pelos módulos (`2.x Nome`), uma linha por módulo, com a fonte.
3. **Integrações**: sistema, sentido, o que trafega e a fonte. Sem nenhuma: "Nenhuma integração com sistemas externos."
4. **Inventário para dimensionamento**: tabela com uma linha por módulo e estas colunas, nesta ordem: `Módulo | Superfície | Itens A(cli)D | Itens SID | Integrações | Fluxos de dados | Fatores de complexidade`. Os fatores vêm com o mecanismo ("tempo real: push", "notificação: e-mail e WhatsApp"). É a entrada da `dimensionamento-ntec`: não mude as colunas sem atualizar também o dimensionamento.
5. **Pontos para a imersão**: o que apareceu nas fontes e não muda o tamanho, um por linha, com a fonte. Sem nenhum: "Nenhum."

Feche com duas linhas:
`Auditoria: N itens verificados, M removidos sem fonte · X páginas.`
`Capa: {logo do cliente + Poli Júnior | só Poli Júnior} · paleta {âncora} / {destaque} / {acento}.` Se o script deu aviso de paleta, diga em meia linha e ofereça usar as cores oficiais da marca.

## Exemplos

**"Monta os requisitos da Coopvale" (com a logo anexada).** Fathom e Granola pela empresa → transcrições das ATs → inventário → falta o meio da integração com a balança → pergunta só isso e para. Com a resposta, redige, audita, gera o PDF com a capa verde da Coopvale e o lockup Coopvale + Poli Júnior, confere as prévias e responde com os blocos do Passo 7.

**"Transforma essas transcrições em DR" (transcrições coladas, sem logo).** As transcrições valem como fonte. Sem lacuna de escopo, a única pergunta é a logo. O CN responde "não tem": `logo_cliente: nenhuma`, capa com a paleta e a logo da Poli Júnior.

## Solução de problemas

| Sintoma | O que fazer |
|---|---|
| Código 2 (marcador interno) | Tire a tag de fonte, o "⚠", o "a confirmar" ou a premissa ("presume-se", "considera-se que") do texto. Premissa vira pergunta ao CN. Não use `--forcar` em documento que vai ao cliente. |
| Código 3 (sintaxe fora do dialeto) | Reescreva as linhas apontadas conforme `references/formato-markdown.md`. Não existe `--forcar` para isso. |
| Código 4 (Chrome não encontrado) | O HTML ficou pronto ao lado do markdown. Diga ao usuário que abra no Chrome e salve como PDF com "Gráficos de plano de fundo" ligado, ou defina `CHROME_PATH`. |
| Código 5 (logo) | Falta `logo_cliente` no front matter ou o arquivo não existe na pasta do markdown. |
| Logo virou mancha branca na capa | A logo tem detalhe interno. Peça ao CN a versão negativa (branca) e gere de novo. |
| Paleta estranha ou aviso de paleta | Peça as cores oficiais da marca ao CN e passe em `cores: destaque=#..., acento=#...`. |
| Passou de 10 páginas de miolo | Corte RN fraca e SID que descreve implementação. Nunca corte funcionalidade ou integração discutida. |

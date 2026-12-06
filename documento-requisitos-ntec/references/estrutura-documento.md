# Estrutura do documento

Usado no Passo 4. O script cuida da capa, das cores, do sumário e do rodapé; aqui está só o texto. A sintaxe de cada linha está em `formato-markdown.md`.

## Sumário
- Front matter
- 1. Visão Geral
- 2. Requisitos Funcionais
- 3. Requisitos Não Funcionais
- 4. Exclusões Explícitas
- Tamanho
- Estilo

## Front matter

| Campo | Obrigatório | O que vai |
|---|---|---|
| `projeto` | sim | Nome do produto, se ele foi usado nas reuniões; senão, o nome da empresa. Vira o título da capa. |
| `subtitulo` | sim | Uma linha que descreve a solução ("Portal de Gestão de Compras"). |
| `cliente` | sim | Nome da empresa como o cliente escreve. Vai na capa e no título do output: "[Requisitos] {cliente} + Poli Júnior" (nome do arquivo e rodapé). |
| `logo_cliente` | sim | Arquivo da logo, relativo à pasta do markdown, ou `nenhuma` quando o CN confirmou que não tem. |
| `cores` | não | Só quando o CN passou as cores da marca ou pediu ajuste: `destaque=#007A9E, acento=#C3CC25`. Papéis: `ancora`, `destaque`, `apoio`, `acento`. |
| `data` | não | Padrão: mês e ano atuais ("dezembro de 2026"). |

## 1. Visão Geral

De dois a quatro parágrafos: o que é a solução e em quais ambientes ela roda; como opera, com o fluxo principal descrito de uma vez; e o objetivo, ligado à dor central levantada com o cliente. Em seguida, `### Notas e Abreviaturas`:

- `A(cli)D: O Aplicativo do Cliente ({ambientes deste projeto}) DEVE...`
- `SID: O Sistema Integrado ({componentes deste projeto}) DEVE...`
- `RN: Regra de Negócio de observância obrigatória, validada no servidor.` (só se for usado)
- `Hardcoded: elemento fixo em código por decisão estratégica expressa do cliente.` (só se for usado)
- Siglas do domínio, só as que aparecem no texto.

## 2. Requisitos Funcionais

Comece por `2.1. Autenticação e Perfis de Acesso` quando houver login. Nomeie cada perfil com uma linha sobre o que ele pode fazer: é isso que o dimensionamento precisa. Depois vêm os módulos, na ordem da jornada principal do usuário; os módulos administrativos e de back-office ficam depois. Por último, `Disponibilização do Produto`, se os ambientes de entrega foram discutidos.

- Cada módulo abre com a linha `**Superfície:** {app mobile | site | painel web}.`, logo abaixo do título.
- `**A(cli)D** {verbo no infinitivo}...` descreve o que a interface oferece: telas, ações e o que o usuário vê.
- `**SID** {verbo no infinitivo}...` descreve o que o sistema garante: regra, persistência, processamento e integração.
- Não repita o mesmo fato nos dois. Uma frase por item, de três a oito itens por módulo.
- Termo de `criterios-dimensionamento.md` aparece com o mecanismo.
- `### Regras de Negócio` só aparece em módulo com regra que mudou o tamanho. A numeração `RN-01, RN-02...` corre pelo documento inteiro.
- `**Hardcoded**` marca uma decisão fixa do cliente. Importa para o dimensionamento porque elimina tela de configuração.

Fluxo de dados, no módulo onde ele acontece:

```
- **SID** consolidar os pedidos de compra das filiais:
  - **Origem:** planilha .xlsx exportada do ERP pelo setor de compras e enviada pela plataforma.
  - **Processamento:** validação de colunas obrigatórias e agrupamento por fornecedor.
  - **Destino:** base da plataforma, exibida no painel de compras.
```

Integração, no módulo que a usa:

```
- **SID** integrar com o {sistema} para {finalidade}:
  - **Sentido:** {envia | recebe | envia e recebe}.
  - **Dados:** {o que trafega}.
  - **Meio:** {API do fornecedor | arquivo | webhook}.
```

## 3. Requisitos Não Funcionais

Cada subseção só aparece se tiver conteúdo com fonte. Use prosa, com `**Rótulo:**` no início do parágrafo quando ajudar.

- `3.1. Plataforma e Arquitetura`: ambientes de entrega; arquitetura em nível macro, só com os componentes que os requisitos exigem (API central, banco, armazenamento de arquivos se houver upload); serviços de terceiros já definidos com o cliente; e sempre o parágrafo fixo abaixo.
- `3.2. Interface e Identidade Visual`: só o que foi discutido (estilo, mobile-first ou desktop-first, marca existente).
- `3.3. Performance`: só se o cliente declarou alguma exigência (tempo real, volume, simultaneidade), com o mecanismo. Nunca invente SLA em segundos.
- `3.4. Segurança e Privacidade`: só o que foi discutido. Se houve dado sensível na conversa (saúde, financeiro, menores), cabe uma linha sobre LGPD.

Parágrafo fixo do 3.1, usado sem alteração e escrito como parágrafo comum:

**Definição tecnológica:** as tecnologias específicas de implementação — linguagens, frameworks, provedores de nuvem e fornecedores de serviços gerenciados não citados nominalmente neste documento — serão formalmente definidas e registradas na Sprint de Refino e Prototipação. Este documento estabelece requisitos arquiteturais independentes de tecnologia, não fixando qualquer stack como decisão definitiva antes dessa validação.

## 4. Exclusões Explícitas

Abra com `Este escopo NÃO contempla os seguintes itens:` e escreva cada item como `- **Título:** frase.`, nesta ordem:

1. **O que foi descartado nas reuniões**, com a decisão como foi tomada.
2. **O que o cliente poderia presumir que está incluso.** O item precisa ser vizinho de algo que está no escopo, não uma lista genérica. O teste: lendo os requisitos, o cliente poderia razoavelmente achar que isso vem junto? Pagamento sugere nota fiscal e conciliação. Painel de indicadores sugere BI e relatórios customizáveis. Dados vindos de planilha ou de sistema antigo sugerem migração do histórico. IA sugere decisão autônoma. Login sugere login social ou SSO. App sugere identidade visual e materiais de marca. Termos de uso sugerem redação jurídica. Confira que nenhuma exclusão contradiz um requisito do documento.
3. **As duas cláusulas fixas**, sempre por último e sem alteração (o PDF as coloca numa caixa de "Cláusulas gerais"):
   - `**Integrações Não Citadas:** não serão realizadas integrações com sistemas, APIs ou serviços de terceiros que não estejam expressamente previstos neste documento.`
   - `**Funcionalidades Não Descritas neste Documento:** qualquer funcionalidade não descrita neste escopo será tratada como solicitação de mudança formal (Change Request), sujeita a reavaliação de prazo e esforço.`

Ponto para a imersão não vira Exclusão: Exclusão é o que não será feito; ponto para a imersão é detalhe do que será feito.

## Tamanho

O teto é de 10 páginas de miolo (fora a capa), e só para projeto muito grande. Como referência, um projeto pequeno (um ou dois módulos) ocupa de 3 a 4 páginas, e um médio, de 5 a 7. O próprio ValeDOC tem 19 páginas: siga a estrutura dele, não a densidade. Se passar do teto, corte detalhe (RN fraca, item SID que descreve implementação). Nunca corte uma funcionalidade ou integração discutida, e nunca reduza fonte ou margem para caber.

## Estilo

Português formal e impessoal, com verbo no infinitivo depois de A(cli)D e SID. Nada de adjetivo de venda ("robusto", "intuitivo", "moderno"). Cite fornecedor de terceiro só se ele foi decidido com o cliente; stack não se cita.

**Nada interno chega ao PDF:** nem tag de fonte, nem "⚠", nem "a confirmar". É anexo de contrato, e as lacunas já foram resolvidas no Passo 3. O script recusa o arquivo se encontrar esses marcadores ou sintaxe fora do dialeto.

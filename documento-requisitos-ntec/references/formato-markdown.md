# Formato do markdown

O `scripts/gerar_pdf.py` só aceita este dialeto. Qualquer outra sintaxe sairia literal no anexo de contrato, então o script recusa o arquivo (código 3) e aponta a linha.

```
---
projeto: {Nome}
subtitulo: {Descrição em uma linha}
cliente: {Empresa}
logo_cliente: {arquivo.png | nenhuma}
---
# 1. Visão Geral
Parágrafo de texto corrido (uma linha = um parágrafo).
### Notas e Abreviaturas
- A(cli)D: O Aplicativo do Cliente (...) DEVE...
# 2. Requisitos Funcionais
## 2.1. Autenticação e Perfis de Acesso
**Superfície:** app mobile e painel web.
- **A(cli)D** disponibilizar...
- **SID** controlar...
  - **Origem:** sub-item (dois espaços antes do hífen)
### Regras de Negócio
- **RN-01** ...
- **Hardcoded** ...
# 3. Requisitos Não Funcionais
## 3.1. Plataforma e Arquitetura
**Ambientes de entrega:** parágrafo com rótulo em negrito.
# 4. Exclusões Explícitas
Este escopo NÃO contempla os seguintes itens:
- **Título:** frase.
```

`#` é seção, `##` é módulo, `###` é rótulo de bloco, `- ` é item, dois espaços e `- ` é sub-item, e `**texto**` é negrito. O script recusa todo o resto: `*` ou `1.` como item, `####`, tabela, `>`, itálico, crase, link e HTML.

## Como cada linha aparece no PDF

| No markdown | No PDF |
|---|---|
| `# 1. Visão Geral` | Título de seção (número na cor de destaque), em página nova. A primeira seção divide a página com o sumário. |
| `## 2.1. Nome` | Título de módulo e entrada no sumário. |
| `### Rótulo` | Rótulo pequeno em caixa alta. `### Notas e Abreviaturas` transforma a lista seguinte em glossário (termo em negrito à esquerda). |
| `**Superfície:** app mobile e painel web.` | "Superfície" seguida de uma pílula por superfície (separe por vírgula ou "e"). |
| `- **A(cli)D** ...`, `- **SID** ...`, `- **RN-01** ...`, `- **Hardcoded** ...` | Item com marcador, a sigla em negrito e o texto, separado do próximo por um fio fino. |
| Item seguido de sub-itens `  - **Origem:** ...` | O item ganha uma caixa lateral com os rótulos (Origem, Processamento, Destino; Sentido, Dados, Meio) em coluna. |
| `**Rótulo:** texto` como parágrafo | Parágrafo com o rótulo em negrito na cor âncora. |
| Itens da seção de Exclusões | Lista numerada 01, 02... As duas cláusulas fixas saem juntas numa caixa "Cláusulas gerais". |

A capa, o sumário, o rodapé (`[Requisitos] {empresa} + Poli Júnior · n / total`), o nome do arquivo e as cores são automáticos.

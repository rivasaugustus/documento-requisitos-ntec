# documento-requisitos-ntec

Skill do NTec (Poli Júnior) que redige o **Documento de Requisitos** de produto, o anexo de contrato que sustenta o dimensionamento, a partir das reuniões no Fathom e no Granola, do chat e do material enviado. Gera o PDF `[Requisitos] {empresa} + Poli Júnior` no padrão visual de documentos para cliente.

## Instalar

1. Baixe a pasta `documento-requisitos-ntec/` (é ela que vai no .zip, não o repositório inteiro).
2. No Claude: Configurações → Capacidades → Skills → enviar o .zip.

## Estrutura

```
documento-requisitos-ntec/
├── SKILL.md                       # fluxo da skill (passos 1 a 7)
├── references/
│   ├── criterios-dimensionamento.md
│   ├── estrutura-documento.md
│   ├── formato-markdown.md
│   └── padrao-visual.md
├── scripts/
│   ├── gerar_pdf.py               # markdown → HTML → PDF (Chrome headless)
│   └── paleta.py                  # paleta e logos a partir da logo do cliente
└── assets/
    ├── estilo.css                 # visual fixo do documento
    ├── logo-polijunior.png
    └── fonts/                     # Fira Sans e DejaVu Sans Mono (subconjunto latino)
```

## O que mudou na 2.2.0

- Título do output: "[Requisitos] {empresa} + Poli Júnior" (nome do arquivo, título do HTML e rodapé das páginas).

## O que mudou na 2.1.1

- A skill é insumo da dimensionamento-ntec (antes apontava para a validacao-tecnica-ntec).

## O que mudou na 2.1.0

- Siglas A(cli)D, SID, RN e Hardcoded só em negrito, sem etiquetas coloridas.
- Regra reforçada: indefinição que afeta o escopo vira aviso ao CN, nunca premissa; o script recusa "presume-se", "considera-se que" e afins.

## O que mudou na 2.0.0 (dez/2026)

- PDF gerado de HTML pelo Chrome headless, no padrão visual de documentos para cliente: capa cheia na cor âncora do cliente com o lockup **logo do cliente + logo da Poli Júnior**, miolo branco, sumário, etiquetas A(cli)D/SID/RN, pílulas de superfície, caixas de fluxo e integração, rodapé com `n / total`.
- Paleta tirada da logo do cliente (`scripts/paleta.py`); sem logo, paleta e logo da Poli Júnior. Cores oficiais podem ser passadas em `cores:` no front matter.
- Sai o template `.docx` e a dependência do LibreOffice.
- SKILL.md enxuto, com o detalhe em `references/`, seguindo o guia da Anthropic para skills.

## Testar o gerador sem o Claude

```bash
python documento-requisitos-ntec/scripts/gerar_pdf.py exemplo.md --saida ./saida
```

O markdown precisa seguir `references/formato-markdown.md`, com `logo_cliente:` apontando para o arquivo da logo (ou `nenhuma`).

## Licenças das fontes

Fira Sans: SIL Open Font License (`assets/fonts/OFL-FiraSans.txt`). DejaVu Sans Mono: licença Bitstream Vera / domínio público das alterações DejaVu.

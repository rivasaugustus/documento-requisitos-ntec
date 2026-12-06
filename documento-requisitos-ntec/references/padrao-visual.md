# Padrão visual do documento de requisitos

Adaptação do padrão visual do NTec para documentos enviados ao cliente (tirado do manual do protótipo da Energisa). A ideia: **documento técnico com acabamento editorial.** A cor do cliente fica concentrada na capa e em poucos detalhes. O miolo é quase todo branco, e a hierarquia vem de tamanho, peso e espaço, não de enfeite.

Tudo isto já está implementado em `assets/estilo.css` e `scripts/gerar_pdf.py`. Este arquivo serve para conferir o PDF e para manter o visual coerente se alguém mexer no CSS.

## Sumário
- O que muda por cliente
- Cor
- Capa e logos
- Tipografia
- Página e espaço
- Componentes
- Checklist antes de enviar

## O que muda por cliente

Só quatro cores, a logo do cliente e o nome. O resto é fixo.

## Cor

Quatro cores de marca e neutros, cada uma com um papel fixo:

| Papel | Onde aparece no documento de requisitos |
|---|---|
| Âncora | fundo da capa, títulos de seção e de módulo, rótulos em negrito |
| Destaque | números de seção, sumário, marcadores dos itens, pílulas de superfície, numeração das exclusões |
| Apoio | borda da caixa de fluxo de dados e de integração |
| Acento | rótulo "DOCUMENTO DE REQUISITOS" na capa e caixa das cláusulas gerais. Só isso. |
| Neutros | texto (quase-preto tingido), texto secundário, linhas e fundos suaves, todos puxados para a cor da marca |

Como o `scripts/paleta.py` escolhe as cores a partir da logo do cliente:

- **Destaque:** a cor mais presente da logo, escurecida até ter contraste 4,5:1 com o branco.
- **Âncora:** a cor mais escura da marca, se já for escura o bastante; senão, o destaque escurecido até o texto branco da capa ficar bem legível (contraste de 10 a 11:1).
- **Acento:** uma cor da logo com matiz bem diferente do destaque (40° ou mais). Se a logo tem uma cor só, uma versão clara do destaque, e o script avisa.
- **Apoio:** uma cor da logo vizinha do destaque; senão, o destaque clareado.
- **Fundos claros:** as mesmas cores a 10 a 12% de intensidade.
- Texto nunca é preto puro.

Logo sem cor (preta, branca, cinza) ou ausente: paleta da Poli Júnior (âncora `#0B2747`, destaque `#004181`, apoio `#2F74C0`, acento `#FF9500`). Se o CN passar as cores oficiais da marca, elas entram em `cores:` no front matter e valem mais que a logo.

## Capa e logos

- Página cheia, sem margem, com fundo na cor âncora.
- No alto à esquerda, o lockup **[logo do cliente] + [logo da Poli Júnior]**, as duas em branco, na mesma altura (18 mm), separadas por um "+" em tom claro. Sem logo do cliente, só a da Poli Júnior.
- No terço central: rótulo "DOCUMENTO DE REQUISITOS" em acento, título (nome do projeto) em 34 pt e subtítulo em tom claro.
- Título do output (nome do arquivo e rodapé das páginas): "[Requisitos] {empresa} + Poli Júnior".
- Rodapé da capa: "Elaborado por NTec · Poli Júnior" e "Para {cliente} · {mês de ano}".
- Sem grafismo inventado: só o bloco de cor com boa tipografia.

As logos viram silhuetas brancas. Isso funciona bem para logotipos com contorno definido. Logo com detalhe interno (letras vazadas, símbolo dentro de um círculo) perde o detalhe: confira na prévia da capa e, se perdeu, peça ao CN a versão negativa (branca) da logo.

Formatos aceitos: PNG com fundo transparente (melhor), PNG ou JPG com fundo branco liso. SVG não: converta antes ou peça PNG.

## Tipografia

- Fira Sans em tudo (pesos 400, 500, 600, 700). As siglas A(cli)D, SID, RN e Hardcoded vão só em negrito, sem caixa nem cor de fundo. As fontes estão em `assets/fonts/`, então o PDF sai igual em qualquer máquina.
- Escala: título da capa 34 pt · seção 18 pt · módulo 12 pt · corpo 10,2 pt · caixas 9,6 pt · pílulas 7,8 pt · rodapé 7,8 pt.

## Página e espaço

- A4, margens de 18 mm em cima, 16 mm nas laterais e 20 mm embaixo (o rodapé fica na margem). A capa não tem margem.
- Cada seção principal começa em página nova. A primeira divide a página com o sumário.
- Nada se parte no meio: itens, caixas e linhas do glossário ficam inteiros, e um título nunca fica sozinho no pé da página.
- Fim de seção curta deixa a página com espaço sobrando, e isso é esperado. O que não pode é sobra causada por um bloco grande empurrado para a página seguinte: aí, encurte o texto do bloco.

## Componentes

| Componente | Uso no documento |
|---|---|
| Título de seção | número em destaque, texto em âncora |
| Item de requisito | marcador, sigla em negrito (A(cli)D, SID, RN, Hardcoded) e texto, com fio fino entre itens |
| Pílula | superfície de cada módulo |
| Caixa lateral (apoio) | detalhe de fluxo de dados e de integração |
| Caixa lateral (acento) | cláusulas gerais, no fim das Exclusões |
| Glossário | Notas e Abreviaturas, com fio fino entre as linhas |
| Sumário | duas colunas, fio fino entre itens, número em destaque |

Linhas de 0,25 a 0,3 mm, cantos de 1,2 a 2 mm, nenhuma sombra.

## Checklist antes de enviar

- [ ] As cores são as do cliente (ou as da Poli Júnior, quando não há logo), e cada uma mantém o mesmo papel no documento inteiro.
- [ ] O acento aparece pouco: rótulo da capa e cláusulas gerais.
- [ ] As logos aparecem inteiras e legíveis na capa.
- [ ] Capa cheia na cor âncora. Miolo branco.
- [ ] Cada seção começa em página nova.
- [ ] Nenhum item, caixa ou título partido ou sozinho no pé da página.
- [ ] Rodapé com número de página em todas as páginas menos a capa.

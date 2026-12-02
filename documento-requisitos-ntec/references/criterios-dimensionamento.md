# Critérios de dimensionamento

Usado no Passo 2 (inventário) e no Passo 3 (lacunas). A pergunta de sempre: **se isso fosse diferente, o projeto ficaria maior ou menor?** Se sim, entra no documento. Se não, vai para os pontos para a imersão, com a fonte.

## Sumário
- Fica ou sai
- Mecanismo, não parâmetro
- O que costuma mudar o tamanho
- Termos que escondem o tamanho
- Superfície
- Dados
- Integrações

## Fica ou sai

Exemplos tirados do ValeDOC, o template de referência do núcleo:

| Fica (muda o tamanho) | Sai (refina na imersão) |
|---|---|
| Aceite atômico: o primeiro profissional que aceitar leva a consulta (concorrência) | Idade calculada na exibição em vez de armazenada |
| Identidade do profissional oculta até a videochamada, garantida na API | Valores monetários guardados em centavos |
| Prontuário imutável, com evoluções como registros novos | Listagens ordenadas por data decrescente |
| Validação documental manual pelo admin, sem integração com conselhos | Lista de campos do formulário de cadastro |

## Mecanismo, não parâmetro

Quando o que importa é o mecanismo e não o parâmetro, mantenha o mecanismo e tire o número. "A cobrança Pix expira" fica. "Em 5 minutos" só entra se o cliente fixou esse valor.

## O que costuma mudar o tamanho

Perfis e granularidade de permissão, ambientes de entrega, número de superfícies por módulo, cada integração, cada fluxo de dados, tempo real e concorrência, upload e armazenamento de arquivos, IA, pagamento, canais de notificação, número de painéis e relatórios, importação ou migração, regras que forçam uma modelagem específica (imutabilidade, versionamento, multiempresa) e uso offline.

## Termos que escondem o tamanho

Algumas palavras do cliente cobrem mecanismos de tamanhos muito diferentes. O documento só usa estes termos com o mecanismo dito. Se as fontes não dizem qual é, é lacuna.

| Quando o cliente diz | O documento precisa dizer | Por que muda o tamanho |
|---|---|---|
| "tempo real" | aviso enviado pelo servidor (push) ou atualização periódica (polling), e de quanto em quanto tempo | push exige canal aberto e trata concorrência; polling é uma consulta repetida |
| "notificação" | o canal: push no app, e-mail, WhatsApp ou aviso dentro do sistema | cada canal é uma integração |
| "relatório" | tela fixa, exportação (PDF ou Excel) ou relatório que o usuário configura | relatório configurável é um construtor, não uma tela |
| "automático" | o gatilho: evento no sistema ou agendamento | agendamento exige rotina em segundo plano |
| "offline" | só consulta ou também registro com sincronização depois | sincronização exige tratamento de conflito |
| "importar" | carga única (migração) ou recorrente | importação recorrente é um fluxo de dados completo |
| "IA" | o que ela faz (classificar, extrair, gerar, responder) e quem decide no fim | decisão sem humano muda o desenho e o risco |

No documento, o termo aparece com o mecanismo: "atualizar o status por aviso do servidor (push)" ou "atualizar o status a cada 30 segundos", nunca "em tempo real" sozinho.

## Superfície

Registre em quais superfícies cada módulo aparece: app mobile, site ou painel web. O mesmo módulo no app e no painel é quase o dobro de interface do mesmo módulo só no painel. Se as fontes não deixam claro, é lacuna.

## Dados

Todo fluxo de dados precisa de origem, processamento e destino. Se uma das três partes não foi discutida, é lacuna.

## Integrações

Toda integração precisa de sistema, sentido (envia, recebe ou ambos), dados que trafegam e meio (API do fornecedor, arquivo, webhook). Integração citada sem o meio é a lacuna que mais muda dimensionamento: sistema legado sem API pode dobrar um módulo.

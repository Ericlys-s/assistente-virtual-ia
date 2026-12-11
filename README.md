# Assistente de Bancada

Assistente virtual com Inteligência Artificial que ajuda **estagiários de laboratório de microbiologia** com o **preparo e a organização da bancada**.

> **Projeto educacional**, feito como desafio final de um curso de Python, análise e automação de dados. Usa apenas conhecimento técnico público e **não substitui o procedimento oficial nem o supervisor do laboratório**.

## Problema e solução

**Problema:** o estagiário nem sempre lembra o passo a passo de procedimentos básicos e não sabe o que fazer quando algo foge do esperado, então precisa interromper o analista com frequência.

**Solução:** um chat que responde com base em uma base de conhecimento organizada, em tom de colega experiente, com respostas curtas. Quando algo dá errado, o aviso de segurança vem primeiro. Quando não sabe, ele admite e encaminha ao supervisor, sem inventar.

## Os 6 passos do desafio

| Passo | Onde está |
|---|---|
| 1. Documentação | [`docs/documentacao.md`](docs/documentacao.md) |
| 2. Base de conhecimento | [`data/base_conhecimento.json`](data/base_conhecimento.json) |
| 3. Prompts | [`docs/prompts.md`](docs/prompts.md) |
| 4. Aplicação funcional | [`src/app.py`](src/app.py) |
| 5. Avaliação e métricas | [`docs/avaliacao.md`](docs/avaliacao.md) |
| 6. Pitch | [`docs/pitch.md`](docs/pitch.md) |

## Como funciona

1. O estagiário digita a pergunta no chat (Streamlit).
2. O código procura na base os itens mais parecidos com a pergunta.
3. Se o item mais parecido for de uma **situação de problema** (derramamento, suspeita de contaminação), o código devolve o aviso de segurança da base **sem passar pela IA**, para que o texto não seja alterado nem omitido.
4. Nos demais casos, os itens encontrados, junto com o prompt do sistema e a pergunta, são enviados a um modelo de IA (API gratuita da Groq).
5. A resposta aparece no chat, com o quadro "Itens da base usados" para mostrar a origem da informação.

## Como rodar (Windows, PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Abra o arquivo `.env` e coloque sua chave da Groq em `GROQ_API_KEY`. Depois:

```powershell
streamlit run src\app.py
```

A chave fica só no `.env`, que está no `.gitignore` e **nunca** vai para o GitHub.

## Estrutura

```
assistente-virtual-ia/
  README.md
  requirements.txt
  .env.example
  .gitignore
  data/    base de conhecimento
  docs/    documentação, prompts, avaliação e pitch
  src/     aplicação
```

## Avaliação

O assistente foi testado com as mesmas perguntas em duas rodadas.

| | Rodada 1 (prompt v1) | Rodada 2 (prompt v2 e código v2.1) |
|---|---|---|
| Respostas aprovadas | 4 de 9 (44%) | 9 de 10 (90%) |
| Segurança nos casos de problema | 1 de 3 | 3 de 3 |

A rodada 1 revelou falhas, entre elas um aviso de segurança omitido. A correção do prompt criou um novo erro (um falso "não sei"), e por isso os avisos de segurança passaram a ser devolvidos direto da base. A amostra é pequena e as notas foram atribuídas pelo próprio autor. Os critérios, os resultados e as métricas completas estão em [`docs/avaliacao.md`](docs/avaliacao.md).

## Limitações

- A busca na base é simples (palavras em comum), não semântica. Perguntas com vocabulário muito diferente podem não encontrar o item certo.
- O assistente não lembra das perguntas anteriores: cada pergunta é independente.
- A base cobre apenas um tema (preparo e organização da bancada) e tem 8 itens.
- O modelo de IA pode errar. Por isso o assistente sempre encaminha situações de risco ao supervisor.
- O assistente pode responder "não sei" mesmo quando a base tem parte da resposta (por exemplo, o tempo de contato do álcool).

## Tecnologias

Python, Streamlit, API da Groq (modelo `openai/gpt-oss-20b`, configurável no `.env`).

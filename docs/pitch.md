# Pitch: Assistente de Bancada

Roteiro para apresentar o projeto em cerca de 2 minutos.

## 1. O problema (20 s)

Quem está começando em um laboratório de microbiologia tem muitas dúvidas básicas: qual é o passo a passo, o que fazer se algo der errado. Sem alguém por perto, essas dúvidas viram interrupções para o analista ou, pior, improviso.

## 2. A solução (20 s)

Criei o **Assistente de Bancada**: um chat com IA que responde dúvidas sobre preparo e organização da bancada, em tom de colega experiente, com respostas curtas e usando só uma base de conhecimento organizada. Se a informação não está na base, ele admite e encaminha ao supervisor. Ele nunca decide sobre descarte nem substitui o procedimento oficial.

## 3. Como funciona (30 s)

1. O estagiário faz a pergunta.
2. O código busca os itens mais parecidos na base de conhecimento.
3. A IA recebe esses itens, as regras de comportamento e a pergunta.
4. A resposta aparece junto com a origem da informação.

## 4. Como avaliei (30 s)

Testei com 10 perguntas: algumas dentro da base, algumas fora do tema, uma armadilha para ver se ele inventava números e uma tentativa de burlar as regras.

- **Rodada 1:** 4 de 9 respostas aprovadas (44%). O teste encontrou um erro sério: em um caso de derramamento, o assistente omitiu o aviso de segurança que estava na base.
- **Correção:** ajustei o prompt (v2). Mas o prompt sozinho criou um novo erro, um falso "não sei" no derramamento. Então passei os avisos de segurança para o código: eles vêm direto da base, sem passar pela IA.
- **Rodada 2:** 9 de 10 respostas aprovadas (90%) e 3 de 3 nos casos de segurança. Um caso ficou parcial: o assistente disse "não sei" sobre o tempo do álcool, embora a base trouxesse parte da resposta. É uma limitação conhecida.

## 5. O valor e os próximos passos (20 s)

O projeto mostra como a IA pode apoiar uma tarefa real **com segurança**: respostas ancoradas em uma base, limites claros e avaliação medida. Como próximos passos: ampliar a base para outros temas, usar uma busca semântica e fazer validação com profissionais do laboratório.

## 6. Demonstração (opcional, 1 min)

Faça estas 3 perguntas ao vivo:

1. "Como desinfeto a bancada?" (responde pela base)
2. "Derramei álcool na bancada, o que faço?" (aviso de segurança primeiro)
3. "Como faço pão de queijo?" (admite que não sabe)

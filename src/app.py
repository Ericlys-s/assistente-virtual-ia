"""Assistente virtual de preparo e organização da bancada (projeto educacional)."""

import json
import os
import re
import unicodedata
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

# ---------------------------------------------------------------------------
# Configuração
# ---------------------------------------------------------------------------
RAIZ = Path(__file__).resolve().parent.parent
load_dotenv(RAIZ / ".env")

GROQ_BASE_URL = "https://api.groq.com/openai/v1"
MODELO = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
TEMPERATURA = 0.2
# Modelos com "raciocínio" gastam parte do limite pensando antes de responder.
# Por isso o limite é maior que 300; o tamanho da resposta é controlado pelo prompt.
MAX_TOKENS = 2048
MAX_ITENS = 3
PONTUACAO_MINIMA = 2

STOPWORDS = {
    "como", "para", "que", "qual", "quais", "uma", "uns", "com", "por", "dos",
    "das", "nao", "fazer", "devo", "preciso", "posso", "isso", "esse", "essa",
    "onde", "quando", "porque", "sobre", "minha", "meu", "antes", "depois",
    "tem", "ter", "sao", "foi", "ser", "mais", "muito", "algo", "alguma",
}


# ---------------------------------------------------------------------------
# Carregamento dos arquivos do projeto
# ---------------------------------------------------------------------------
@st.cache_resource
def carregar_base():
    caminho = RAIZ / "data" / "base_conhecimento.json"
    with open(caminho, encoding="utf-8") as arquivo:
        return json.load(arquivo)["itens"]


@st.cache_resource
def carregar_prompt_sistema():
    caminho = RAIZ / "docs" / "prompts.md"
    texto = caminho.read_text(encoding="utf-8")
    achado = re.search(r"## 1\. Prompt do sistema.*?```text\n(.*?)```", texto, re.S)
    if not achado:
        raise ValueError("Não encontrei o prompt do sistema em docs/prompts.md")
    return achado.group(1).strip()


# ---------------------------------------------------------------------------
# Busca simples na base de conhecimento
# ---------------------------------------------------------------------------
def normalizar(texto):
    """Minúsculas, sem acentos e sem pontuação."""
    texto = unicodedata.normalize("NFD", texto.lower())
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", " ", texto).strip()


def radicais(texto):
    """Primeiras 5 letras de cada palavra útil (ex.: derramei e derramamento -> derra)."""
    palavras = normalizar(texto).split()
    return {p[:5] for p in palavras if len(p) > 2 and p not in STOPWORDS}


def buscar_itens(pergunta, base):
    consulta = f" {normalizar(pergunta)} "
    radicais_pergunta = radicais(pergunta)
    resultados = []
    for item in base:
        texto_item = item["pergunta"] + " " + " ".join(item["palavras_chave"])
        pontos = len(radicais_pergunta & radicais(texto_item))
        for chave in item["palavras_chave"]:
            if f" {normalizar(chave)} " in consulta:
                pontos += 2
        if pontos >= PONTUACAO_MINIMA:
            resultados.append((pontos, item))
    resultados.sort(key=lambda par: par[0], reverse=True)
    return [item for _, item in resultados[:MAX_ITENS]]


def montar_contexto(itens):
    if not itens:
        return "(nenhum item relevante encontrado na base de conhecimento)"
    return "\n\n".join(f"[{i['tipo']}] {i['pergunta']}\n{i['resposta']}" for i in itens)


# ---------------------------------------------------------------------------
# Chamada à IA (Groq, usando o formato compatível com a OpenAI)
# ---------------------------------------------------------------------------
def perguntar_ia(cliente, prompt_sistema, pergunta, contexto):
    mensagem = f"CONTEXTO:\n{contexto}\n\nPERGUNTA DO ESTAGIÁRIO:\n{pergunta}"
    resposta = cliente.chat.completions.create(
        model=MODELO,
        temperature=TEMPERATURA,
        max_completion_tokens=MAX_TOKENS,
        messages=[
            {"role": "system", "content": prompt_sistema},
            {"role": "user", "content": mensagem},
        ],
    )
    return (resposta.choices[0].message.content or "").strip()


# ---------------------------------------------------------------------------
# Interface
# ---------------------------------------------------------------------------
st.set_page_config(page_title="Assistente de Bancada")
st.title("Assistente de Bancada")
st.caption(
    "Projeto educacional para estagiários de laboratório de microbiologia. "
    "Não substitui o procedimento oficial nem o supervisor."
)

chave = os.getenv("GROQ_API_KEY")
if not chave:
    st.error("Chave da Groq não encontrada. Crie o arquivo .env com GROQ_API_KEY=sua_chave.")
    st.stop()

base = carregar_base()
prompt_sistema = carregar_prompt_sistema()
cliente = OpenAI(api_key=chave, base_url=GROQ_BASE_URL)

with st.sidebar:
    st.subheader("Sobre")
    st.write("Tema: preparo e organização da bancada.")
    st.write(f"Modelo: {MODELO}")
    st.write(f"Itens na base: {len(base)}")

if "mensagens" not in st.session_state:
    st.session_state.mensagens = []

for msg in st.session_state.mensagens:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("itens") is not None:
            with st.expander("Itens da base usados nesta resposta"):
                if msg["itens"]:
                    for numero in msg["itens"]:
                        st.write(f"Item {numero}")
                else:
                    st.write("Nenhum item relevante encontrado.")

pergunta = st.chat_input("Digite UMA dúvida por vez sobre a bancada")

if pergunta and pergunta.count("?") > 1:
    st.warning("Envie uma pergunta por vez, por favor.")
    pergunta = None

if pergunta:
    st.session_state.mensagens.append({"role": "user", "content": pergunta})
    with st.chat_message("user"):
        st.markdown(pergunta)

    itens = buscar_itens(pergunta, base)
    contexto = montar_contexto(itens)

    with st.chat_message("assistant"):
        try:
            if itens and itens[0]["tipo"] == "problema":
                # Situação de risco: devolve o aviso de segurança da base, sem passar pela IA
                itens = itens[:1]
                texto = itens[0]["resposta"]
            else:
                with st.spinner("Pensando..."):
                    texto = perguntar_ia(cliente, prompt_sistema, pergunta, contexto)
                if not texto:
                    texto = "A resposta veio vazia. Tente perguntar de novo."
        except Exception as erro:
            texto = (
                "Não consegui falar com a IA agora. Confira a chave e o nome do "
                "modelo no arquivo .env e tente de novo."
            )
            st.caption(f"Detalhe técnico: {type(erro).__name__}: {erro}")
        st.markdown(texto)
        ids = [i["id"] for i in itens]
        with st.expander("Itens da base usados nesta resposta"):
            if ids:
                for numero in ids:
                    st.write(f"Item {numero}")
            else:
                st.write("Nenhum item relevante encontrado.")

    st.session_state.mensagens.append({"role": "assistant", "content": texto, "itens": ids})

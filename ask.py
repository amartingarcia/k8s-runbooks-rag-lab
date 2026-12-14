"""Paso 3: RAG completo. Buscar documentos y pedir al LLM que responda con ellos."""

import sys

from langchain_core.documents import Document
from langchain_ollama import ChatOllama

from config import CHAT_MODEL
from search import retrieve

# Instrucciones en inglés y el idioma pedido al FINAL: con llama3.2 funciona
# mejor que pedir "responde en español" al principio (ver README).
PROMPT_TEMPLATE = """You are a Kubernetes assistant.
Answer the question using ONLY the context below.
If the context does not contain the answer, say you do not know.
Be concise.

Context:
{context}

Question: {question}

Respuesta en español:"""


def build_prompt(question: str, docs: list[Document]) -> str:
    """Construye el prompt pegando los documentos como contexto.

    Esta es la idea central de RAG: el LLM no conoce nuestros runbooks, así
    que se los damos dentro del propio prompt.

    Args:
        question: La pregunta del usuario.
        docs: Los documentos recuperados.

    Returns:
        El texto completo que se envía al LLM.
    """
    context = "\n".join(f"- {doc.page_content}" for doc in docs)
    return PROMPT_TEMPLATE.format(context=context, question=question)


def answer(question: str) -> str:
    """Responde una pregunta usando los runbooks como fuente.

    Args:
        question: La pregunta del usuario.

    Returns:
        La respuesta del LLM.
    """
    docs = retrieve(question)
    prompt = build_prompt(question, docs)
    llm = ChatOllama(model=CHAT_MODEL, temperature=0)
    return llm.invoke(prompt).content


def main() -> None:
    """Pide una pregunta e imprime la respuesta."""
    question = " ".join(sys.argv[1:]) or input("Pregunta: ")
    print(answer(question))


if __name__ == "__main__":
    main()

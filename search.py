"""Paso 2: buscar los documentos más parecidos a una pregunta."""

import sys

from langchain_core.documents import Document

from config import TOP_K
from store import get_store


def retrieve(question: str) -> list[Document]:
    """Devuelve los TOP_K documentos más parecidos a la pregunta.

    Args:
        question: La pregunta del usuario.

    Returns:
        Documentos ordenados del más parecido al menos parecido.
    """
    return get_store().similarity_search(question, k=TOP_K)


def main() -> None:
    """Pide una pregunta y muestra qué documentos recupera, con su distancia."""
    question = " ".join(sys.argv[1:]) or input("Pregunta: ")
    results = get_store().similarity_search_with_score(question, k=TOP_K)
    for doc, distance in results:
        # Distancia: cuanto MÁS BAJA, más parecido.
        print(f"[{distance:.3f}] {doc.id}: {doc.page_content}")


if __name__ == "__main__":
    main()

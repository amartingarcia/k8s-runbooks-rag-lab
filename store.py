"""Acceso a la base de vectores (Chroma)."""

from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings

from config import COLLECTION_NAME, DB_DIR, EMBEDDING_MODEL


def get_store() -> Chroma:
    """Abre (o crea) la base de vectores en disco.

    Chroma necesita saber QUÉ modelo de embeddings usar: el mismo que
    convierte los documentos en vectores convierte después las preguntas.

    Returns:
        La base de vectores lista para guardar o buscar.
    """
    embeddings = OllamaEmbeddings(model=EMBEDDING_MODEL)
    return Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=str(DB_DIR),
    )

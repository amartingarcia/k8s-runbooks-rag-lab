"""Paso 1: convertir los documentos en vectores y guardarlos en Chroma."""

from documents import DOCUMENTS
from store import get_store


def main() -> None:
    """Indexa todos los documentos.

    Si ya existen (mismo id) se actualizan, así que se puede ejecutar varias
    veces sin duplicar nada.
    """
    store = get_store()
    store.add_texts(
        texts=[doc["text"] for doc in DOCUMENTS],
        ids=[doc["id"] for doc in DOCUMENTS],
    )
    print(f"Indexados {len(DOCUMENTS)} documentos.")


if __name__ == "__main__":
    main()

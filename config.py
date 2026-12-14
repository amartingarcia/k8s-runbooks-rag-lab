"""Configuración compartida por todos los scripts del laboratorio."""

from pathlib import Path

# Modelo que redacta la respuesta final (se descarga con `ollama pull`).
CHAT_MODEL = "llama3.2"

# Modelo que convierte texto en vectores (embeddings).
EMBEDDING_MODEL = "nomic-embed-text"

# Carpeta donde Chroma guarda los vectores. Se crea sola al indexar.
DB_DIR = Path(__file__).parent / "chroma_db"

# Nombre de la "tabla" dentro de Chroma.
COLLECTION_NAME = "runbooks"

# Cuántos fragmentos recuperamos por cada pregunta.
TOP_K = 2


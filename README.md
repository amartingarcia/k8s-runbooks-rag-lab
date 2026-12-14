# Laboratorio RAG: Ollama + Chroma + LangChain

Un laboratorio pequeño para entender **RAG** (*Retrieval-Augmented Generation*)
con herramientas gratuitas y locales: **Ollama** (modelos), **Chroma** (base de
vectores) y **LangChain** (pegamento entre ambos).

## ¿Qué es RAG? La idea en 30 segundos

Un LLM no conoce tus documentos internos. RAG resuelve eso en dos pasos:

1. **Buscar** en tus documentos los fragmentos más relacionados con la pregunta.
2. **Pegarlos en el prompt** y pedirle al LLM que responda usando solo eso.

```
                 (una sola vez)
 documentos ──► embeddings ──► Chroma
                                  │
 pregunta ──► embedding ──► buscar los 2 más parecidos
                                  │
                      prompt = fragmentos + pregunta
                                  │
                                 LLM ──► respuesta
```

## Cómo se relacionan los ficheros

Cada flecha significa "importa de". Arriba, las piezas compartidas; abajo, los
scripts que ejecutas tú.

```
 CAPA 1  datos y ajustes     config.py             documents.py
                                  │                     │
 CAPA 2  conexión a Chroma    store.py ◄── config       │
                                  │                     │
 CAPA 3  búsqueda             search.py ◄── store, config
                                  │                     │
 CAPA 4  lo que ejecutas      index_docs.py  search.py  ask.py  evaluate.py
                                (paso 1)     (paso 2)  (paso 3)  (paso 4)
```

Quién conecta con quién en la capa 4:

```
index_docs.py ──► documents.py + store.py
ask.py        ──► search.py (retrieve) + config.py (CHAT_MODEL)
evaluate.py   ──► search.py (retrieve) + documents.py (EVAL_QUESTIONS)
```

`search.py` es también el paso 2, y `evaluate.py` usa `retrieve()` igual que
`ask.py`.

Resumen en palabras:

| Fichero | Usa | Lo usan |
|---|---|---|
| `config.py` | nada | `store.py`, `search.py`, `ask.py` |
| `documents.py` | nada | `index_docs.py`, `evaluate.py` |
| `store.py` | `config.py` | `index_docs.py`, `search.py` |
| `search.py` | `store.py`, `config.py` | `ask.py`, `evaluate.py` |
| `index_docs.py` | `documents.py`, `store.py` | (lo ejecutas tú) |
| `ask.py` | `search.py`, `config.py` | (lo ejecutas tú) |
| `evaluate.py` | `documents.py`, `search.py` | (lo ejecutas tú) |

Idea clave: **`retrieve()` en `search.py` se escribe una vez y se reutiliza** en
`ask.py` y `evaluate.py`. Así lo que mides es exactamente lo que usa el RAG.

## Conceptos clave

| Concepto | Qué es | Dónde se ve |
|---|---|---|
| **Embedding** | Lista de números que representa el *significado* de un texto. Textos parecidos dan listas parecidas. | `store.py` |
| **Base de vectores** | Guarda textos junto a sus embeddings y busca por parecido. | `index_docs.py`, `search.py` |
| **Distancia** | Cuánto se separan dos embeddings. **Más baja = más parecido.** | `search.py` |
| **top-k** | Cuántos fragmentos se recuperan por pregunta (`TOP_K = 2`). | `config.py` |
| **Prompt de RAG** | Prompt que incluye los fragmentos como contexto. | `ask.py` |
| **Evaluación** | Comprobar con preguntas conocidas si la búsqueda acierta. | `evaluate.py` |

## Requisitos

- **Python 3.11 a 3.14.** No uses 3.15: Chroma depende de `pandas`, que todavía
  no se instala en 3.15.
- [Ollama](https://ollama.com/) en ejecución.

## Preparación

```bash
# 1. Modelos de Ollama (el segundo solo si no lo tienes)
ollama pull nomic-embed-text     # convierte texto en embeddings (~270 MB)
ollama pull llama3.2             # redacta la respuesta

# 2. Entorno virtual con Python 3.14
python3.14 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Los 4 pasos

Ejecútalos en orden desde esta carpeta, con el entorno virtual activo.

### Paso 1: indexar (`index_docs.py`)

Convierte los mini runbooks de `documents.py` en embeddings y los guarda en
`chroma_db/`.

```
documents.py ──► index_docs.py ──► store.py ──► Ollama (nomic-embed-text) ──► chroma_db/
  (textos)        (recorre)       (abre Chroma)   (texto → números)            (disco)
```

```bash
python index_docs.py
# Indexados 6 documentos.
```

Se puede repetir sin miedo: cada documento tiene un `id`, así que se
actualiza en lugar de duplicarse.

### Paso 2: buscar (`search.py`)

Muestra los 2 documentos más parecidos a tu pregunta, con su distancia.

```
pregunta ──► search.py ──► store.py ──► Ollama: embedding de la pregunta
                                              │
                          Chroma: compara con los guardados, devuelve TOP_K
                                              │
                                  [distancia] id: texto   (sin LLM)
```

```bash
python search.py "My pod keeps crashing and restarting"
# [0.604] crashloop: CrashLoopBackOff: ...
# [0.714] pending: Pending pod: ...
```

Fíjate en que **no hace falta repetir las palabras del documento**: busca por
significado. Aquí todavía no interviene ningún LLM.

### Paso 3: RAG completo (`ask.py`)

Busca los fragmentos, los pega en el prompt y deja que `llama3.2` responda en
español.

```
pregunta ──► ask.py ──► retrieve() (search.py) ──► TOP_K documentos
               │                                        │
               └──► build_prompt(): reglas + documentos + pregunta
                                   │
                                   ▼
                       ChatOllama (llama3.2) ──► respuesta en español
```

El prompt incluye la regla "usa **solo** el contexto; si no está, di que no
sabes". Es lo que evita que invente.

```bash
python ask.py "Mi pod se reinicia sin parar, ¿qué hago?"
# Si tu pod se reinicia sin parar, debes revisar los logs de la anterior
# ejecución con 'kubectl logs <pod> --previous' ...

python ask.py "How do I bake a cake?"
# No sé.
```

La segunda pregunta no está en los runbooks y el modelo lo admite en lugar de
inventar. Esa es la gracia de RAG.

### Paso 4: evaluar (`evaluate.py`)

Lanza las preguntas de prueba (con palabras distintas a las del documento) y
cuenta cuántas veces se recupera el documento correcto.

```
EVAL_QUESTIONS (documents.py) ──► evaluate.py ──► retrieve() ──► ¿está `expected`?
   pregunta + id esperado                          (search.py)     ──► top-1 / top-k
```

```bash
python evaluate.py
# OK   esperado=crashloop  recuperado=['crashloop', 'pending']
# ...
# top-1: 6/6
# top-k: 6/6
```

Solo mide la **búsqueda**, no al LLM. Cuidado: si añades un documento nuevo,
revisa que `expected` use su `id` (la evaluación también puede tener bugs).

- **top-1**: el documento correcto es el primer resultado.
- **top-k**: aparece entre los `TOP_K` resultados.

## Experimentos para aprender

1. Añade una pregunta difícil a `EVAL_QUESTIONS`, por ejemplo en español
   (`"Mi pod se reinicia sin parar"`). Comprueba que top-1 falla y top-k acierta.
2. Cambia `TOP_K` a `1` y repite `evaluate.py` y `ask.py`. Sin la red de
   seguridad, el fallo aparece y el LLM responde `No sé.`.
3. Arregla la causa: el documento `crashloop-es` (runbook en español) ya está en
   `documents.py`. Ejecuta `index_docs.py`, y actualiza `expected` a
   `crashloop-es`. Con ello debería dar 6/6.
4. Compara distancias en español e inglés con `search.py`: los embeddings rinden
   mejor en inglés.
5. (Extra) Añade un umbral de distancia en `retrieve()` para descartar
   resultados lejanos.

## Estructura

```
config.py       Modelos, carpeta de la base y TOP_K
documents.py    Los runbooks y las preguntas de evaluación
store.py        Abre la base de vectores (Chroma + embeddings)
index_docs.py   Paso 1: guardar los documentos
search.py       Paso 2: buscar por similitud (función retrieve)
ask.py          Paso 3: RAG completo
evaluate.py     Paso 4: medir aciertos
```

## Problemas habituales

| Síntoma | Causa y solución |
|---|---|
| `pip install` falla compilando `pandas` | Estás en Python 3.15. Crea el entorno con `python3.14`. |
| `connection refused` o error de Ollama | Ollama no está en marcha. Abre la app o ejecuta `ollama serve`. |
| `model "nomic-embed-text" not found` | Falta `ollama pull nomic-embed-text`. |
| La búsqueda no devuelve nada útil | Falta el paso 1 (`python index_docs.py`). |
| El LLM responde "Lo siento, no puedo ayudarte" | `llama3.2` es sensible al prompt. Pedir el idioma al **final** (`Respuesta en español:`) funciona mejor que al principio. |
| Respuestas raras con pocos documentos | Con solo 5 documentos, el 2.º resultado suele ser ruido. Es normal y por eso existe `evaluate.py`. |

## Limpieza

```bash
rm -rf chroma_db     # borra la base de vectores; se recrea con el paso 1
```

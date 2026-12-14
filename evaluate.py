"""Paso 4: medir si la búsqueda recupera el documento correcto."""

from documents import EVAL_QUESTIONS
from search import retrieve


def main() -> None:
    """Lanza cada pregunta de prueba y cuenta los aciertos.

    - top-1: el documento esperado es el primer resultado.
    - top-k: el documento esperado aparece entre los TOP_K resultados.
    """
    hits_top1 = 0
    hits_topk = 0

    for item in EVAL_QUESTIONS:
        ids = [doc.id for doc in retrieve(item["question"])]
        expected = item["expected"]
        # `ids and ...` evita un error si la base está vacía (falta el paso 1).
        if ids and ids[0] == expected:
            hits_top1 += 1
        found = expected in ids
        if found:
            hits_topk += 1
        mark = "OK  " if found else "FAIL"
        print(f"{mark} esperado={expected:<14} recuperado={ids}")

    total = len(EVAL_QUESTIONS)
    print(f"\ntop-1: {hits_top1}/{total}")
    print(f"top-k: {hits_topk}/{total}")


if __name__ == "__main__":
    main()

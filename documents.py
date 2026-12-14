"""Documentos de ejemplo (mini runbooks) y preguntas para evaluar.

Están en inglés a propósito: el modelo de embeddings `nomic-embed-text`
funciona mejor en inglés. La respuesta final sí se pide en español.
"""

# Cada documento tiene un id (para identificarlo) y un texto.
DOCUMENTS: list[dict[str, str]] = [
    {
        "id": "crashloop",
        "text": (
            "CrashLoopBackOff: the container starts and then crashes again and "
            "again. Read the previous run logs with 'kubectl logs <pod> "
            "--previous' and look for application errors or missing configuration."
        ),
    },
    {
        "id": "image-pull",
        "text": (
            "ImagePullBackOff: Kubernetes cannot download the container image. "
            "Check that the image name and tag exist and that the registry "
            "credentials (imagePullSecrets) are correct."
        ),
    },
    {
        "id": "oom",
        "text": (
            "OOMKilled: the container used more memory than its limit and was "
            "killed. Increase resources.limits.memory or fix the memory leak "
            "in the application."
        ),
    },
    {
        "id": "pending",
        "text": (
            "Pending pod: the scheduler cannot find a node for it. Run "
            "'kubectl describe pod' and look for insufficient CPU or memory, "
            "node selectors that match nothing, or taints without tolerations."
        ),
    },
    {
        "id": "node-notready",
        "text": (
            "Node NotReady: the node stopped reporting to the control plane. "
            "Check the kubelet with 'systemctl status kubelet', look for disk "
            "or memory pressure, and verify network connectivity."
        ),
    },
    # Experiment: Spanish translations of the documents
    {
        "id": "crashloop-es",
        "text": (
            "CrashLoopBackOff: el contenedor se inicia y, a continuación, se bloquea una y otra vez."
            "Lee los registros de ejecuciones anteriores con el comando 'kubectl logs <pod> "
            "--previous' y busca errores de la aplicación o configuraciones que falten."
        ),
    },
]

# Preguntas con el documento que DEBERÍA recuperarse (usadas en evaluate.py).
# Están redactadas con otras palabras para comprobar que la búsqueda es por
# significado y no por coincidencia exacta de texto.
EVAL_QUESTIONS: list[dict[str, str]] = [
    {"question": "My app keeps restarting, where do I see why?", "expected": "crashloop"},
    {"question": "The image cannot be downloaded from the registry", "expected": "image-pull"},
    {"question": "The container was killed for using too much RAM", "expected": "oom"},
    {"question": "A pod never gets scheduled on any node", "expected": "pending"},
    {"question": "A worker machine stopped responding to the cluster", "expected": "node-notready"},
    {"question": "Mi pod se reinicia sin parar", "expected": "crashloop-es"},
]

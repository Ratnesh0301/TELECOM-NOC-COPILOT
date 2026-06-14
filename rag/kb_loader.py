from pathlib import Path


def load_kb():

    path = Path(
        "knowledge_base/telecom_runbooks.txt"
    )

    return path.read_text()
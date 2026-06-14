import uuid

from rag.chroma_store import ChromaManager


class IncidentMemory:

    def __init__(self):

        self.store = ChromaManager()

    def remember_incident(
        self,
        incident_text: str
    ):

        self.store.add_document(
            doc_id=str(uuid.uuid4()),
            text=incident_text
        )
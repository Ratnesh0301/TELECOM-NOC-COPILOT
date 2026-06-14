from rag.chroma_store import ChromaManager


class IncidentRetriever:

    def __init__(self):

        self.store = ChromaManager()

    def search_similar_incidents(
        self,
        query: str
    ):

        return self.store.search(query)
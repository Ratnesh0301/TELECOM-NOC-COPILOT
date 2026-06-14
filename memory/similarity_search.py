
from rag.retriever import IncidentRetriever


class SimilarIncidentSearch:

    def __init__(self):

        self.retriever = IncidentRetriever()

    def search(
        self,
        query: str
    ):

        return self.retriever.search_similar_incidents(
            query
        )
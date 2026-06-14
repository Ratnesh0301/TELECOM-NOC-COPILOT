from memory.similarity_search import (
    SimilarIncidentSearch
)


class IncidentLookupTool:

    def __init__(self):

        self.search_engine = (
            SimilarIncidentSearch()
        )

    def run(self, query: str):

        return self.search_engine.search(
            query
        )
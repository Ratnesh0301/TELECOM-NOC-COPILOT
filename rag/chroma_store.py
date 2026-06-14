from chromadb import PersistentClient


class ChromaManager:

    def __init__(self):

        self.client = PersistentClient(
            path="./chroma_db"
        )

        self.collection = self.client.get_or_create_collection(
            name="telecom_incidents"
        )

    def add_document(
        self,
        doc_id: str,
        text: str
    ):

        self.collection.add(
            ids=[doc_id],
            documents=[text]
        )

    def search(
        self,
        query: str,
        n_results: int = 3
    ):

        return self.collection.query(
            query_texts=[query],
            n_results=n_results
        )
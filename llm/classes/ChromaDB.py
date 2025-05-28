import os
from typing import Optional

from langchain_chroma import Chroma

class ChromaDB:
    def __init__(self, embedding_function, collection_name: str='mga_guidelines', persist_directory:Optional[str]=None):
        self.embedding_function = embedding_function
        self.collection_name = collection_name
        self.persist_directory = persist_directory or os.getenv('CHROMA_DB_PERSIST_DIRECTORY')
        
    def initialize_db(self) -> Chroma:
        chroma_db = Chroma(
            collection_name=self.collection_name,
            embedding_function=self.embedding_function,
            persist_directory=self.persist_directory
        )
        return chroma_db

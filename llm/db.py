from .classes.ChromaDB import ChromaDB
from .embedding import embedding_function

chroma = ChromaDB(embedding_function=embedding_function)
chroma_db = chroma.initialize_db()
import os

from .classes.MongoDB import MongoDB
from .classes.ChromaDB import ChromaDB
from .embedding import embedding_function


chroma = ChromaDB(embedding_function=embedding_function)
chroma_db = chroma.initialize_db()

mongo_client = MongoDB(
    db_url=os.getenv('DB_MGA_SUGGESTOR_URL'), 
    db_name=os.getenv('DB_MGA_SUGGESTOR_NAME'), 
    direct_connection=False,
    )



prompts_db = mongo_client.get_collection('prompts')

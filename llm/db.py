import os

from .classes.MongoDB import MongoDB
from .classes.ChromaDB import ChromaDB
from .embedding import embedding_function
from .classes.MongoDBAtlas import MongoDBAtlas


chroma = ChromaDB(embedding_function=embedding_function)
chroma_db = chroma.initialize_db()

mongo_db_client = MongoDB(
    db_url=os.getenv('DB_MGA_SUGGESTOR_URL'), 
    db_name=os.getenv('DB_MGA_SUGGESTOR_NAME'), 
    direct_connection=False,
    )

mongo_db_atlas_client = MongoDBAtlas(
    db_url=os.getenv('DB_ATLAS_VECTOR_MGA_SUGGESTOR_URL'),
    db_name=os.getenv('DB_MGA_SUGGESTOR_NAME'),
)


prompts_db = mongo_db_client.get_collection('prompts')
guidelines_db = mongo_db_atlas_client.atlas_vector_search(
    collection_name='testing',
    embedding_function=embedding_function,
)

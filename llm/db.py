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

mongo_db_atlas_client = MongoDB(
    db_url=os.getenv('DB_ATLAS_VECTOR_MGA_SUGGESTOR_URL'),
    db_name=os.getenv('DB_MGA_SUGGESTOR_NAME'),
    direct_connection=False
)

mongo_atlas_vector_search = MongoDBAtlas(
    db_url=os.getenv('DB_ATLAS_VECTOR_MGA_SUGGESTOR_URL'),
    db_name=os.getenv('DB_MGA_SUGGESTOR_NAME'),
)


prompts_db = mongo_db_client.get_collection('prompts')
mgas_db = mongo_db_atlas_client.get_collection('mga')
companies_db = mongo_db_atlas_client.get_collection('companies')
guidelines_db = mongo_db_atlas_client.get_collection('guidelines')
vector_search_db = mongo_atlas_vector_search.atlas_vector_search(
    collection_name='testing',
    embedding_function=embedding_function,
)

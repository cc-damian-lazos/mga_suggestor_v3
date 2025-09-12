from langchain_mongodb.vectorstores import MongoDBAtlasVectorSearch

from llm.embedding import embedding_function
from llm.functions import vectorize_query




# class VectorSearch:
#     def __init__(self, db_name, auth_source='admin', direct_connection: bool | str='true'):
#         self.db_name = db_name
#         self.auth_source = auth_source
#         self.direct_connection = direct_connection

#     def atlas_vector_search(self, documents, collection):
#         try:
#             vector_store = MongoDBAtlasVectorSearch.from_documents(
#                 documents=documents,
#                 embedding=embedding_function,
#                 collection=collection,
#                 index_name='vector_index',
#                 authSource=self.auth_source,
#                 directConnection=self.direct_connection,
#             )
#             return vector_store
#         except Exception as e:
#             print(f'Error al conectar con la db de Mongo Atlas: {e}')

class VectorSearch:
    def __init__(self, connection_string, db_name, embedding_function, index_name="guidelines_index"):
        self.connection_string = connection_string
        self.db_name = db_name
        self.embedding_function = embedding_function
        self.index_name = index_name

    def _get_vector_search_model(self, collection_name):
        namespace = f"{self.db_name}.{collection_name}"
        return MongoDBAtlasVectorSearch.from_connection_string(
            connection_string=self.connection_string,
            namespace=namespace,
            embedding=self.embedding_function,
            index_name=self.index_name,
        )

    def search_by_string_query(self, collection_name, query, k=5, include_scores=True):
        vector_search_model = self._get_vector_search_model(collection_name)
        return vector_search_model.similarity_search(
            query=query,
            k=k,
            include_scores=include_scores
        )

    def search_by_vector(self, collection_name, embedding_vector, k=5, include_scores=True):
        vector_search_model = self._get_vector_search_model(collection_name)
        return vector_search_model.similarity_search_by_vector(
            embedding=embedding_vector,
            k=k,
            include_scores=include_scores,
        )
    
    

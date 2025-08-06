from langchain_mongodb.vectorstores import MongoDBAtlasVectorSearch


class MongoDBAtlas:
    def __init__(self, db_url, db_name, auth_source='admin', direct_connection: bool | str='true'):
        self.db_url = db_url
        self.db_name = db_name
        self.auth_source = auth_source
        self.direct_connection = direct_connection
        
    def atlas_vector_search(self, collection_name, embedding_function):
        try:
            vector_store = MongoDBAtlasVectorSearch.from_connection_string(
                connection_string=self.db_url,
                namespace=f'{self.db_name}.{collection_name}',
                embedding=embedding_function,
                index_name='vector_index',
                authSource=self.auth_source, 
                directConnection=self.direct_connection, 
            )
            return vector_store
        except Exception as e:
            print(f'Error al conectar con la db de Mongo Atlas: {e}')
            
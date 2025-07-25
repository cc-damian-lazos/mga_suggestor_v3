from pymongo import MongoClient
from langchain_mongodb.loaders import MongoDBLoader

class MongoDB:
    def __init__(self, db_url, db_name, auth_source='admin', direct_connection='true'):
        self.db_url = db_url
        self.db_name = db_name
        self.client = MongoClient(
            host=db_url, 
            authSource=auth_source, 
            directConnection=direct_connection, 
            )
        self.db = self.client[db_name]
        
    def get_collection(self, collection_name, schema=False):
        try:
            return self.db.create_collection(collection_name)
        except:
            pass
        
        if schema:
            self.db.command('collMod', collection_name, validator=schema)
        
        return self.db[collection_name]
    
    def document_loader(self, collection_name, mga_name):
        loader = MongoDBLoader.from_connection_string(
            connection_string=self.db_url,
            db_name=self.db_name,
            collection_name=collection_name,
            filter_criteria={'mga': 'amwins'},
            metadata_names=['mga']
        )
        docs = loader.load()
        return docs



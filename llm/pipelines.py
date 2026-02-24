from llm.db import guidelines_db, mgas_db
from llm.embedding import embedding_function


class PipelineVectorSearch:
    suggestions = []
    
    def __init__(self,
                 state, 
                 businessExperience,
                 operationRadius,
                 commodities,
                 drivers,
                 coverages,
                 vehicles,
                 additional_comments):
        self.state = state
        self.businessExperience = businessExperience
        self.operationRadius = operationRadius
        self.commodities = commodities
        self.drivers = drivers
        self.coverages = coverages
        self.vehicles = vehicles
        self.additional_comments = additional_comments
        self.filtered_ids = None
        
    
    def normalize_ids_list(self, documents):
        if not self.filtered_ids:
            return [document['_id'] for document in documents]
        
        new_filtered_ids = {}
        for document in documents:
            if document['_id'] in self.filtered_ids:
                new_filtered_ids.add(document['_id'])
        self.filtered_ids = new_filtered_ids
            
    
    def create_base_pipeline(self, path, numCandidates=5000, limit=20, index="guidelines_index"):
        pipeline = [
        {
            "$vectorSearch": {
                "queryVector": self.query_vector,
                "path": path,
                "numCandidates": numCandidates,
                "limit": limit,
                "index": index,
                # "filter": {"_id": {"$in": list(self.filtered_ids)}}
            }
        },
        {
            "$addFields": {
                "score": {"$meta": "vectorSearchScore"}
            }
        }
        ]
        if self.filtered_ids:
            pipeline.append(
                {
                    "$addFields": { "score": {"$meta": "vectorSearchScore"} }
                }
            )
        return pipeline
    
    
    def query_vector(self, text):
        return embedding_function.embed_query(f"query: {text}")
    
    
    def filter_docs_id(self, guidelines_documents):
        
        if not self.filtered_ids:
            ids = [guideline['_id'] for guideline in guidelines_documents]

            self.filtered_ids = ids
            return self.filtered_ids
        elif self.filtered_ids:
            ids = [guideline['_id'] for guideline in guidelines_documents if guideline['_id'] in self.filtered_ids]
            self.filtered_ids = ids
            return self.filtered_ids
        else:
            return 'No results found'
    
    
    def query_state(self, path="embedding_accessStates"):
        pipeline = self.create_base_pipeline(path=path)
        query_vector = self.query_vector(text=self.state)
        pipeline[0]['$vectorSearch']['queryVector'] = query_vector
        field_filter = {
            "$match": { "$or": [
                    {"details.accessStates": {"$elemMatch": {"name": {"$regex": f"{self.state}|Todos", "$options": "i"}}}},
                    {"details.accessStates": {"$regex": f"{self.state}|Todos", "$options": "i"}}
                ]
            }
        }
        
        pipeline.append(field_filter)
        query_guidelines_db = guidelines_db.aggregate(pipeline=pipeline)
        
        ids = self.filter_docs_id(query_guidelines_db)
        

        return ids
    

    
    
    def query_businessExperience(self, path="embedding_businessExperience"):
        pipeline = self.create_base_pipeline(path=path)
        query_vector = self.query_vector(text=self.businessExperience)
        pipeline[0]['$vectorSearch']['queryVector'] = query_vector
        new_business_variations = [
            'new business', 
            'new venture', 
            'new businesses',
            'new ventures', 
            'nuevo negocio', 
            'nuevos negocios'
            ]
        
        
        if self.businessExperience.casefold() in new_business_variations or self.businessExperience == 0 or self.businessExperience == '0':
            field_filter = {
                "$match": {
                    "details.guidelines.businessExperience": {"$regex": f"{self.businessExperience}|new business|new venture|new businesses|new ventures|nuevo negocio|nuevos negocios", "$options": "i"}
                }
            }
            pipeline.append(field_filter)
            
        query_businessExperience_db = guidelines_db.aggregate(pipeline=pipeline)
        
        ids = self.filter_docs_id(query_businessExperience_db)
        return ids      


    def query_operationRadius(self, path="embedding_operationRadius"):
        pipeline = self.create_base_pipeline(path=path)
        query_vector = self.query_vector(text=self.operationRadius)
        pipeline[0]['$vectorSearch']['queryVector'] = query_vector
        unlimited_operationRadius_variations = [
            'unlimited',
            'long haul',
            'long-haul',
            'ilimitadas',
            'larga distancia'
        ]
        
        if self.operationRadius == 500 or self.operationRadius == '500' or self.operationRadius in unlimited_operationRadius_variations:
            field_filter = {
                "$match": {
                    "details.guidelines.operationRadius": {"$regex": f"{self.operationRadius}|unlimited|long haul|long-haul|ilimitadas|larga distancia", "$options": "i"}
                }
            }
            pipeline.append(field_filter)
            
        query = guidelines_db.aggregate(pipeline)
        return query


    def query_commodities(self, path="embedding_commodities", filter_type="all"):
        pipeline = self.create_base_pipeline(path=path, numCandidates=8000, limit=100)
        query_text = ", ".join(self.commodities) if isinstance(self.commodities, list) else self.commodities
        query_vector = self.query_vector(text=query_text)
        pipeline[0]['$vectorSearch']['queryVector'] = query_vector

        if filter_type == "any":
            field_filter = {
                "$match": {
                    "$and": [
                        {"details.guidelines.commodities.0": {"$exists": True}},
                        {
                            "$or": [
                                {
                                    "$and": [
                                        {"details.guidelines.commodities": {"$regex": commodity, "$options": "i"}},
                                        {"$nor": [
                                            {"details.guidelines.commodities": {"$regex": f"No aceptan {commodity}", "$options": "i"}},
                                            {"details.guidelines.commodities": {"$regex": f"No hacen {commodity}", "$options": "i"}},
                                            {"details.guidelines.commodities": {"$regex": f"No {commodity}", "$options": "i"}}
                                        ]}
                                    ]
                                }
                                for commodity in self.commodities
                            ]
                        }
                    ]
                }
            }

        elif filter_type == "all":
            field_filter = {
                "$match": {
                    "$and": [
                        {"details.guidelines.commodities.0": {"$exists": True}},
                        *[
                            {
                                "$and": [
                                    {"details.guidelines.commodities": {"$regex": commodity, "$options": "i"}},
                                    {"$nor": [
                                        {"details.guidelines.commodities": {"$regex": f"No aceptan {commodity}", "$options": "i"}},
                                        {"details.guidelines.commodities": {"$regex": f"No hacen {commodity}", "$options": "i"}},
                                        {"details.guidelines.commodities": {"$regex": f"No {commodity}", "$options": "i"}}
                                    ]}
                                ]
                            }
                            for commodity in self.commodities
                        ]
                    ]
                }
            }

        else:
            if isinstance(self.commodities, list):
                commodities_regex = "|".join(self.commodities)
            else:
                commodities_regex = self.commodities

            field_filter = {
                "$match": {
                    "$and": [
                        {"details.guidelines.commodities": {"$regex": commodities_regex, "$options": "i"}},
                        {"details.guidelines.commodities.0": {"$exists": True}},
                        {"$nor": [
                            {"details.guidelines.commodities": {"$regex": f"No aceptan {commodities_regex}", "$options": "i"}},
                            {"details.guidelines.commodities": {"$regex": f"No hacen {commodities_regex}", "$options": "i"}},
                            {"details.guidelines.commodities": {"$regex": f"No {commodities_regex}", "$options": "i"}}
                        ]}
                    ]
                }
            }

        pipeline.append(field_filter)
        query = guidelines_db.aggregate(pipeline=pipeline)
        return query


    def query_drivers(self, path="embedding_drivers"):
        '''No util por el momento, pero si es importante desarrollarla para mejorar la 
        precisión de los resultados. Este filtro queda pendiente.'''
        pass
    
    
    def query_coverages(self, path="embedding_coverages", filter_type="all"):
        pipeline = self.create_base_pipeline(path=path)
        query_vector = self.query_vector([coverage['name'] for coverage in self.coverages])
        pipeline[0]['$vectorSearch']['queryVector'] = query_vector
        coverage_names_variations = {
            'Auto Liability': [
                'AL (Autoliability)',
                'Autoliability',
                'Auto Liability',
                'Liability',
                'AL'
            ],
            'Cargo': [
                'Motor Trucking Cargo',
                'Motor Truck Cargo',
                'MTC (Cargo)',
                'Cargo',
                'MTC',
            ],
            'Physical Damage': [
                'PD (Physical Damage)',
                'PD',
                'Physical Damage',
                'APD'
            ],
            'General Liability': [
                'GL',
                'GL (General Liability)',
                'General Liability'
            ],
            'Workers Compensation': [
                'WC',
                'Workers Comp',
                'Workers'
            ]
        }
        
        conditions = []
        for coverage in self.coverages:
            variations = coverage_names_variations.get(coverage['name'], [coverage['name']])
            condition = {"$or": [{"details.coverages": {"$elemMatch": {"name": {"$regex": variation, "$options": "i"}}}} for variation in variations]}
            conditions.append(condition)

        if filter_type == "any":
            field_filter = {"$match": {"$and": [{"details.coverages.0": {"$exists": True}}, {"$or": conditions}]}}
        elif filter_type == "all":
            field_filter = {"$match": {"$and": [{"details.coverages.0": {"$exists": True}}, *conditions]}}

        pipeline.append(field_filter)
        return guidelines_db.aggregate(pipeline)
    
    
    def query_vehicles(self):
        pipeline = self.create_base_pipeline(path="embedding_vehicles", numCandidates=100, limit=20)
        query_text = ", ".join(vehicle['type'] for vehicle in self.vehicles)
        query_vector = self.query_vector(query_text)
        pipeline[0]['$vectorSearch']['queryVector'] = query_vector
        vehicle_types = [vehicle['type'] for vehicle in self.vehicles]

        nor_conditions = []
        for vehicle_type in vehicle_types:
            nor_conditions.extend([
                {"details.guidelines.vehicles": {"$regex": f"No aceptan {vehicle_type}", "$options": "i"}},
                {"details.guidelines.vehicles": {"$regex": f"No hacen {vehicle_type}", "$options": "i"}},
                {"details.guidelines.vehicles": {"$regex": f"No {vehicle_type}", "$options": "i"}},
            ])

        field_filter = {
            "$match": {
                "$and": [
                    {"details.guidelines.vehicles.0": {"$exists": True}},
                    {"$nor": nor_conditions}
                ]
            }
        }
    
    
        pipeline.append(field_filter)
        return guidelines_db.aggregate(pipeline)



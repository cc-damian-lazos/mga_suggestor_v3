from llm.db import guidelines_db


class PipelineVectorSearch:
    suggestions = []
    
    def __init__(self,
                 query_vector,
                 path,
                 state, 
                 years_of_experience,
                 miles,
                 commodities,
                 drivers,
                 coverages,
                 vehicles,
                 additional_comments):
        self.query_vector = query_vector
        self.path = path
        self.state = state
        self.years_of_experience = years_of_experience
        self.miles = miles
        self.commodities = commodities
        self.drivers = drivers
        self.coverages = coverages
        self.vehicles = vehicles
        self.additional_comments = additional_comments
        
    def create_base_pipeline(self, numCandidates=5000, limit=20, index="guidelines_index"):
        pipeline = [
            {
                "$vectorSearch": {
                    "queryVector": self.query_vector,
                    "path": self.path,
                    "numCandidates": numCandidates,
                    "limit": limit,
                    "index": index
                }
            },
            {
                "$addFields": {
                    "score": {"$meta": "vectorSearchScore"}
                }
            }
        ]
        return pipeline
    
    def query_state(self):
        state_filter = {
            "$match": {
                "$or": [
                    {"details.accessStates": {"$elemMatch": {"name": {"$regex": f"{self.state}|Todos", "$options": "i"}}}},
                    {"details.accessStates": {"$regex": f"{self.state}|Todos", "$options": "i"}}
                ]
            }
        }
        
        pipeline = self.create_base_pipeline()
        pipeline.append(state_filter)
        
        query = guidelines_db.aggregate(pipeline=pipeline)
        return query
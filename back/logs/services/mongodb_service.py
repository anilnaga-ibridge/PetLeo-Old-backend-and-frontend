# from mongo_client import MongoDBClient


# class MongoDBService:
#     def __init__(self, collection_name):
#         self.client = MongoDBClient()
#         self.collection = self.client.get_collection(collection_name)

#     def insert(self, data):
#         return self.collection.insert_one(data)

#     def find(self, query=None, projection=None):
#         query = query or {}
#         return list(self.collection.find(query, projection))

#     def update(self, query, update_data):
#         return self.collection.update_one(query, {"$set": update_data})

#     def delete(self, query):
#         return self.collection.delete_one(query)


from bson import Binary
import uuid

from back.mongo_client import MongoDBClient

class MongoDBService:
    def __init__(self, collection_name):
        self.client = MongoDBClient()
        self.collection = self.client.get_collection(collection_name)

    def _convert_uuids(self, data):
        """ Recursively converts UUID fields to bson.Binary. """
        if isinstance(data, dict):
            return {k: self._convert_uuids(v) for k, v in data.items()}
        elif isinstance(data, list):
            return [self._convert_uuids(item) for item in data]
        elif isinstance(data, uuid.UUID):
            return Binary.from_uuid(data)
        return data

    def insert(self, data):
        data = self._convert_uuids(data)  # Convert UUIDs before inserting
        return self.collection.insert_one(data)

    def update(self, query, update_data):
        update_data = self._convert_uuids(update_data)  # Convert UUIDs before updating
        return self.collection.update_one(query, {"$set": update_data})

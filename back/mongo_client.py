from bson import UuidRepresentation
from pymongo import MongoClient
from django.conf import settings


class MongoDBClient:
    def __init__(self):
        self.client = MongoClient(
            host=settings.MONGO_CONFIG['HOST'],
            port=settings.MONGO_CONFIG['PORT'],
            username=settings.MONGO_CONFIG.get('USERNAME'),
            password=settings.MONGO_CONFIG.get('PASSWORD'),
            authSource=settings.MONGO_CONFIG.get('AUTH_SOURCE'),
            uuidRepresentation=UuidRepresentation.STANDARD,
        )
        self.db = self.client[settings.MONGO_CONFIG['DB_NAME']]

    def get_collection(self, collection_name):
        return self.db[collection_name]

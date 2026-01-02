from bson import Binary
from pymongo import MongoClient
from django.conf import settings
from datetime import datetime


def log_user_activity(user_id, activity_type, contact, status, message):
    print(f"Logging activity: {activity_type}, User: {user_id}, Status: {status}")
    """
    Log user activity to MongoDB.

    :param user_id: The ID of the user performing the activity
    :param activity_type: Type of activity (e.g., 'registration', 'login', etc.)
    :param contact: Contact information of the user
    :param status: Activity status ('success' or 'failure')
    :param message: Activity details or messages
    """
    try:
        client = MongoClient(settings.MONGO_CONFIG['HOST'])
        db = client[settings.MONGO_CONFIG['DB_NAME']]
        activity_logs = db['user_activity_logs']  # Collection name

        log_data = {
            'user_id': Binary.from_uuid(user_id) if user_id else None,
            'activity_type': activity_type,
            'contact': contact,
            'status': status,
            'message': message,
            'timestamp': datetime.now(),
        }
        result = activity_logs.insert_one(log_data)
        print(f"Activity log inserted with ID: {result.inserted_id}")
    except Exception as e:
        print(f"Error logging user activity to MongoDB: {e}")

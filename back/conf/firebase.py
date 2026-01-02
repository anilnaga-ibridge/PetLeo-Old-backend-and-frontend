# import os
# import firebase_admin
# from firebase_admin import credentials, messaging

# # Get the absolute path to the conf directory
# BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# # Define the correct path to your Firebase credentials
# FIREBASE_CREDENTIALS_PATH = os.path.join(BASE_DIR, "conf", "firebase_credentials.json")

# # Ensure the file exists
# if not os.path.exists(FIREBASE_CREDENTIALS_PATH):
#     raise FileNotFoundError(f"Firebase credentials file not found: {FIREBASE_CREDENTIALS_PATH}")

# # Initialize Firebase Admin SDK
# if not firebase_admin._apps:  # Avoid reinitialization issues
#     cred = credentials.Certificate(FIREBASE_CREDENTIALS_PATH)
#     firebase_admin.initialize_app(cred)

# def send_push_notification(token, title, body, data=None):
#     """
#     Sends a push notification to a specific user.
#     :param token: Firebase device token
#     :param title: Notification title
#     :param body: Notification body
#     :param data: Optional data payload (dict)
#     """
#     message = messaging.Message(
#         notification=messaging.Notification(title=title, body=body),
#         token=token,
#         data=data if data else {}
#     )
#     response = messaging.send(message)
#     return response

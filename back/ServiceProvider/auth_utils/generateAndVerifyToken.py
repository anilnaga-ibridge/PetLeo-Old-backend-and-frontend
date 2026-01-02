# utils/token_utils.py 
import ast
import hashlib
import jwt
from datetime import datetime, timedelta, timezone
from django.conf import settings
from cryptography.fernet import Fernet
from rest_framework.exceptions import AuthenticationFailed

class TokenGenerator:
    def __init__(self):
        self.JWT_SECRET = settings.SECRET_KEY
        self.JWT_ALGORITHM = 'HS256'
        self.ENCRYPTION_KEY = settings.FERNET_KEY
        self.ACCESS_TOKEN_EXPIRE_MINUTES = 1440  # 1 day
        self.REFRESH_TOKEN_EXPIRE_DAYS = 30

    def encrypt_data(self, data: dict) -> str:
        """Encrypt sensitive data before including in token"""
        fernet = Fernet(self.ENCRYPTION_KEY)
        return fernet.encrypt(str(data).encode()).decode()

    def create_access_token(self, user_data: dict) -> str:
        """ 1. No expiry time for super admin
            2. proper expiry time set for the Main users and sub-users as well
        """
        """Create JWT access token with encrypted user data"""
        is_superadmin = user_data.get('user_role') == 'superAdmin'

        # Encrypt sensitive user data
        encrypted_data = self.encrypt_data({
            'user_id': str(user_data.get('id')),
            'role': user_data.get('user_role'),
            'contact': user_data.get('contact'),
            'email': user_data.get('email')
        })

        payload = {
            'iat': datetime.now(timezone.utc),
            'sub': str(user_data.get('id')),
            'data': encrypted_data,
            'token_type': 'access'
        }

        if not is_superadmin:
            expires_delta = timedelta(minutes=self.ACCESS_TOKEN_EXPIRE_MINUTES)
            payload['exp'] = datetime.now(timezone.utc) + expires_delta

        # print("[Token] Encrypting user data:", {
        #     'user_id': str(user_data.get('id')),
        #     'role': user_data.get('user_role'),
        #     'contact': user_data.get('contact'),
        #     'email': user_data.get('email')
        # })
        return jwt.encode(payload, self.JWT_SECRET, algorithm=self.JWT_ALGORITHM)

    def create_refresh_token(self, user_id: str) -> str:
        """Create JWT refresh token"""
        expires_delta = timedelta(days=self.REFRESH_TOKEN_EXPIRE_DAYS)
        expire = datetime.now(timezone.utc) + expires_delta
        # print("[DEBUG] Access token expire time (UTC):", expire)
        
        payload = {
            'exp': expire,
            'iat': datetime.now(timezone.utc),
            'sub': user_id,
            'token_type': 'refresh'
        }
        
        return jwt.encode(payload, self.JWT_SECRET, algorithm=self.JWT_ALGORITHM)
    
    def verify_token(self, token: str) -> dict:
        try:
            unverified_payload = jwt.decode(
                token,
                self.JWT_SECRET,
                algorithms=[self.JWT_ALGORITHM],
                options={"verify_signature": False}
            )

            encrypted_data = unverified_payload.get('data', '')
            # print("[Token] Encrypted user data:", encrypted_data)

            if encrypted_data:
                try:
                    decrypted_data = Fernet(self.ENCRYPTION_KEY).decrypt(encrypted_data.encode()).decode()
                    # print("[Token] Decrypted user data (raw):", decrypted_data)
                    user_data = ast.literal_eval(decrypted_data)
                except Exception as e:
                    print("[Token] Decryption error:", str(e))
                    raise AuthenticationFailed('Invalid encrypted user data')

            role = user_data.get('role', '')

            payload = jwt.decode(
                token,
                self.JWT_SECRET,
                algorithms=[self.JWT_ALGORITHM],
                options={"verify_exp": role != 'superAdmin', "leeway": 300}
            )

            payload['user_data'] = user_data
            return payload

        except jwt.ExpiredSignatureError:
            print("[Token] Token expired.")
            raise AuthenticationFailed("Token has expired. Please login again.")
        except jwt.PyJWTError as e:
            print(f"[Token] Token verification failed: {str(e)}")
            raise AuthenticationFailed("Invalid token. Please login again.")
        except Exception as e:
            print(f"[Token] Unknown error: {str(e)}")
            raise AuthenticationFailed("Token verification failed.")

    def get_token_hash(self, token):
        return hashlib.sha256(token.encode()).hexdigest()

    # 1 expiry set for all user including super admin
    # def create_access_token(self, user_data: dict) -> str:
    #     """Create JWT access token with encrypted user data"""
    #     expires_delta = timedelta(minutes=self.ACCESS_TOKEN_EXPIRE_MINUTES)
    #     # expire = datetime.utcnow() + expires_delta
    #     expire = datetime.now(timezone.utc) + expires_delta
        
    #     # Encrypt sensitive user data
    #     encrypted_data = self.encrypt_data({
    #         'user_id': str(user_data.get('id')),
    #         'role': user_data.get('user_role'),
    #         'contact': user_data.get('contact'),
    #         'email': user_data.get('email')
    #     })
        
    #     payload = {
    #         'exp': expire,
    #         # 'iat': datetime.utcnow(),
    #         'iat': datetime.now(timezone.utc),
    #         'sub': str(user_data.get('id')),
    #         'data': encrypted_data,
    #         'token_type': 'access'
    #     }
    #     print("[Token] Encrypting user data:", {
    #     'user_id': str(user_data.get('id')),
    #     'role': user_data.get('user_role'),
    #     'contact': user_data.get('contact'),
    #     'email': user_data.get('email')
    #     })
    #     return jwt.encode(payload, self.JWT_SECRET, algorithm=self.JWT_ALGORITHM)
    
    #1st priority
    # def verify_token(self, token: str) -> dict:
    #     """
    #     Verify and decode token:
    #     - Super admin: skips expiration check
    #     - Others: validate expiration
    #     - Decrypt embedded user data
    #     """
    #     try:
    #         # First decode without exp check to get role
    #         unverified_payload = jwt.decode(
    #             token,
    #             self.JWT_SECRET,
    #             algorithms=[self.JWT_ALGORITHM],
    #             options={"verify_signature": False}
    #         )

    #         encrypted_data = unverified_payload.get('data', '')
    #         role = None

    #         if encrypted_data:
    #             try:
    #                 decrypted_data = Fernet(self.ENCRYPTION_KEY).decrypt(encrypted_data.encode()).decode()
    #                 user_data = ast.literal_eval(decrypted_data)
    #                 role = user_data.get('role')
    #             except Exception as e:
    #                 raise AuthenticationFailed('Invalid encrypted user data')

    #         # Decode with or without exp check based on role
    #         payload = jwt.decode(
    #             token,
    #             self.JWT_SECRET,
    #             algorithms=[self.JWT_ALGORITHM],
    #             options={"verify_exp": role != 'superAdmin', "leeway": 300}
    #         )

    #         # Add decrypted user_data to payload
    #         payload['user_data'] = user_data

    #         if 'exp' in payload:
    #             expiration = datetime.fromtimestamp(payload['exp'], timezone.utc)
    #             print("[DEBUG] Token expires at (UTC):", expiration)
    #         print("[DEBUG] Current time (UTC):", datetime.now(timezone.utc))

    #         return payload

    #     except jwt.ExpiredSignatureError:
    #         print("[Token] Token expired.")
    #         raise AuthenticationFailed("Token has expired. Please login again.")
    #     except jwt.PyJWTError as e:
    #         print(f"[Token] Token verification failed: {str(e)}")
    #         raise AuthenticationFailed("Invalid token. Please login again.")
    #     except Exception as e:
    #         print(f"[Token] Unknown error: {str(e)}")
    #         raise AuthenticationFailed("Token verification failed.")
    
    #2nd priority
    # def verify_token(self, token: str) -> dict:
    #     """Verify and decode token
    #         1. checking the user role/type the moving forward with the verification as per the user type.
    #         2. Skipping super admin expiry time 
    #     """
    #     try:
    #         # First decode without verifying expiration to extract role
    #         unverified_payload = jwt.decode(
    #             token,
    #             self.JWT_SECRET,
    #             algorithms=[self.JWT_ALGORITHM],
    #             options={"verify_signature": False}
    #         )

    #         encrypted_data = unverified_payload.get('data', '')
    #         role = None

    #         if encrypted_data:
    #             decrypted_data = Fernet(self.ENCRYPTION_KEY).decrypt(encrypted_data.encode()).decode()
    #             user_data = ast.literal_eval(decrypted_data)
    #             role = user_data.get('role')

    #         # Now decode again with/without exp check
    #         payload = jwt.decode(
    #             token,
    #             self.JWT_SECRET,
    #             algorithms=[self.JWT_ALGORITHM],
    #             options={"verify_exp": role != 'superAdmin', "leeway": 300}
    #         )

    #         # Add decrypted user_data to payload
    #         if encrypted_data:
    #             payload['user_data'] = user_data

    #         if 'exp' in payload:
    #             expiration = datetime.fromtimestamp(payload['exp'], timezone.utc)
    #             print("[DEBUG] Token expires at (UTC):", expiration)
    #         print("[DEBUG] Current time (UTC):", datetime.now(timezone.utc))

    #         return payload

    #     except jwt.ExpiredSignatureError:
    #         print("[Token] Token expired.")
    #         return None
    #     except jwt.PyJWTError as e:
    #         print(f"Token verification failed: {str(e)}")
    #         return None


    # 1 Verifying token for all the users and also checking the expiry.
    # def verify_token(self, token: str) -> dict:
    #     """Verify and decode token"""
    #     try:
    #         payload = jwt.decode(
    #             token,
    #             self.JWT_SECRET,
    #             algorithms=[self.JWT_ALGORITHM],
    #             options={'verify_exp': True, 'leeway': 300}
    #         )
            
    #         if payload.get('token_type') == 'access':
    #             # Decrypt the user data
    #             fernet = Fernet(self.ENCRYPTION_KEY)
    #             encrypted_data = payload.get('data', '')
    #             if encrypted_data:
    #                 decrypted_data = fernet.decrypt(encrypted_data.encode()).decode()
    #                 payload['user_data'] = ast.literal_eval(decrypted_data)
                    
            
    #         expiration = datetime.fromtimestamp(payload['exp'], timezone.utc)
    #         print("[DEBUG] Token expires at (UTC):", expiration)
    #         print("[DEBUG] Current time (UTC):", datetime.now(timezone.utc))
    #         if expiration < datetime.now(timezone.utc):
    #             raise jwt.ExpiredSignatureError('Token Expired')
            
    #         return payload
    #     except jwt.PyJWTError as e:
    #         print(f"Token verification failed: {str(e)}")
    #         return None
        
    
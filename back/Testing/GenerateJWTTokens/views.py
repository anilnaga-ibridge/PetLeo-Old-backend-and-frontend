from rest_framework_simplejwt.tokens import RefreshToken

def generate_user_token(self, user):
    # Create refresh and access tokens
    refresh = RefreshToken.for_user(user)
    access_token = str(refresh.access_token)
    
    # Return the tokens
    return {
        'access_token': access_token,
        'refresh_token': str(refresh),
    }

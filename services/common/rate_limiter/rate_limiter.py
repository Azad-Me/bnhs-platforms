from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from fastapi import Request


def decrypt_decode_(request:Request) -> dict:
    jwt_token_ = request.headers['authentication-token']          
    return jwt_token_

def get_user_id_from_jwt(request: Request):
    user_details_decoded = decrypt_decode_(request)
    return user_details_decoded if user_details_decoded else None
    
limiter = Limiter(key_func= lambda request: get_user_id_from_jwt(request))

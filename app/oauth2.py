from fastapi import Depends, status, HTTPException
from jose import JWTError, jwt
from datetime import datetime, timedelta
from . import schemas, database, models
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from .config import settings

oauth2_scheme = OAuth2PasswordBearer(tokenUrl='login')

#secret_key
#Algorithm
#Expiration Time

SECRET_KEY = settings.secret_key
ALGORITHM = settings.algorithm
ACCESS_TOKEN_EXPIRE_MINUTES = settings.access_token_expire_minutes

def create_access_token(data: dict): #it's gonna have a payload, we're passing it in as a dictionary
    to_encode = data.copy()#we're making a copy of the data, cos we're going to manipulate a few things and we don't want to change the original values

    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire})

    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

    return encoded_jwt

def verify_access_token(token: str, credentials_exception):

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

        id: str = payload.get("user_id")

        if id is None:
            raise credentials_exception
        token_data = schemas.TokenData(id = str(id))
    except JWTError:
        raise credentials_exception
    
    return token_data
    

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(database.get_db)):
    credentials_exception = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=f"Could not validate credentials", headers={"WWW-Authenticate": "Bearer"})

    token = verify_access_token(token, credentials_exception)

    user = db.query(models.User).filter(models.User.id == token.id).first()

    return user








# oauth2_scheme = OAuth2PasswordBearer(tokenUrl='login')
# ```

# **What it does:**

# 1. **Creates a security scheme object** - `OAuth2PasswordBearer` is a FastAPI class that implements OAuth2 password flow with Bearer tokens.

# 2. **Tells FastAPI where to get tokens** - When you use `Depends(oauth2_scheme)` in a function parameter, it automatically:
#    - Looks for the `Authorization` header in incoming requests
#    - Expects the format: `Authorization: Bearer <token>`
#    - Extracts the token portion (everything after "Bearer ")
#    - Passes that token string to your function

# 3. **The `tokenUrl='login'` parameter** - This tells FastAPI's automatic documentation (Swagger UI) where users should go to get a token. It's used for:
#    - The "Authorize" button in Swagger docs
#    - Automatically POSTing to `/login` when users try to authenticate in the docs
#    - It's **just for documentation** - it doesn't create the `/login` endpoint for you

# **Example flow:**

# When a request comes in with:
# ```
# Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
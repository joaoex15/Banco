from datetime import datetime, timedelta
from typing import Optional
from jose import jwt, JWTError
from passlib.context import CryptContext
from fastapi import HTTPException, status, Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from sqlalchemy import select
from database.database import get_db
from models.pessoa import Pessoa

# Configurações
SECRET_KEY = "chave-secreta-para-jwt"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Use o esquema bcrypt com configuração para senhas longas
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
    # Configuração específica para bcrypt
    bcrypt__default_rounds=12,
    # Truncar senhas automaticamente se forem muito longas
    bcrypt__truncate_error=True
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """Gera hash da senha, truncando automaticamente se necessário"""
    # Truncar senha para 72 bytes (limite do bcrypt)
    # Convertendo para bytes e depois de volta para string se necessário
    if isinstance(password, str):
        # Se a senha for muito longa, truncar
        if len(password.encode('utf-8')) > 72:
            # Truncar mantendo caracteres UTF-8 válidos
            password_bytes = password.encode('utf-8')[:72]
            # Decodificar de volta, ignorando bytes incompletos
            password = password_bytes.decode('utf-8', 'ignore')
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> Pessoa:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    
    user = db.get(Pessoa, user_id)
    if user is None:
        raise credentials_exception
    return user
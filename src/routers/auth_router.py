from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from sqlalchemy import select
import uuid
from datetime import timedelta
from database.database import get_db
from models.pessoa_fisica import PessoaFisica
from models.pessoa_juridica import PessoaJuridica
from schemas.schemas import PessoaCreate, PessoaResponse, Token
from auth.auth import (
    get_password_hash, verify_password, create_access_token,
    ACCESS_TOKEN_EXPIRE_MINUTES
)

router = APIRouter(prefix="/auth", tags=["Autenticação"])

@router.post("/registrar/pf", response_model=PessoaResponse)
def registrar_pessoa_fisica(
    pessoa: PessoaCreate,
    cpf: str,
    db: Session = Depends(get_db)
):
    # Verificar se email já existe
    db_user = db.execute(
        select(PessoaFisica).where(PessoaFisica.email == pessoa.email)
    ).scalar_one_or_none()
    if db_user:
        raise HTTPException(status_code=400, detail="Email já registrado")
    
    # Verificar se CPF já existe
    db_cpf = db.execute(
        select(PessoaFisica).where(PessoaFisica.cpf == cpf)
    ).scalar_one_or_none()
    if db_cpf:
        raise HTTPException(status_code=400, detail="CPF já registrado")
    
    # Criar pessoa física
    hashed_password = get_password_hash(pessoa.senha)
    db_user = PessoaFisica(
        id=str(uuid.uuid4()),
        nome=pessoa.nome,
        email=pessoa.email,
        senha=hashed_password,
        cpf=cpf
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@router.post("/registrar/pj", response_model=PessoaResponse)
def registrar_pessoa_juridica(
    pessoa: PessoaCreate,
    cnpj: str,
    db: Session = Depends(get_db)
):
    # Verificar se email já existe
    db_user = db.execute(
        select(PessoaJuridica).where(PessoaJuridica.email == pessoa.email)
    ).scalar_one_or_none()
    if db_user:
        raise HTTPException(status_code=400, detail="Email já registrado")
    
    # Verificar se CNPJ já existe
    db_cnpj = db.execute(
        select(PessoaJuridica).where(PessoaJuridica.cnpj == cnpj)
    ).scalar_one_or_none()
    if db_cnpj:
        raise HTTPException(status_code=400, detail="CNPJ já registrado")
    
    # Criar pessoa jurídica
    hashed_password = get_password_hash(pessoa.senha)
    db_user = PessoaJuridica(
        id=str(uuid.uuid4()),
        nome=pessoa.nome,
        email=pessoa.email,
        senha=hashed_password,
        cnpj=cnpj
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@router.post("/login", response_model=Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    from models.pessoa import Pessoa
    
    user = db.execute(
        select(Pessoa).where(Pessoa.email == form_data.username)
    ).scalar_one_or_none()
    
    if not user or not verify_password(form_data.password, user.senha):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou senha incorretos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.id}, expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}
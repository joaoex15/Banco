from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select
from typing import List
from database.database import get_db
from auth.auth import get_current_user
from models.pessoa import Pessoa
from schemas.schemas import ContaCreate, ContaResponse, PessoaResponse  # Adicione PessoaResponse
from services.conta_service import ContaService

router = APIRouter(prefix="/contas", tags=["Contas"])

@router.post("/", response_model=ContaResponse)
def criar_conta(
    conta: ContaCreate,
    current_user: Pessoa = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    tipo_conta_str = conta.tipo.value
    return ContaService.criar_conta(db, current_user.id, tipo_conta_str)

@router.get("/", response_model=List[ContaResponse])
def listar_contas(
    current_user: Pessoa = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return ContaService.listar_contas(db, current_user.id)

@router.get("/me", response_model=PessoaResponse)  # Corrigir para PessoaResponse
def get_me(current_user: Pessoa = Depends(get_current_user)):
    return current_user
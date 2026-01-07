from pydantic import BaseModel, field_validator
import re
from typing import Optional, List
from datetime import datetime
from enum import Enum as PyEnum

# Enum para tipo de conta
class TipoContaEnum(str, PyEnum):
    CORRENTE = "corrente"
    POUPANCA = "poupanca"

# Enum para operações
class TipoOperacaoEnum(str, PyEnum):
    DEPOSITO = "deposito"
    SAQUE = "saque"
    TRANSFERENCIA = "transferencia"

class PessoaBase(BaseModel):
    nome: str
    email: str
    
    @field_validator('email')
    @classmethod
    def validate_email(cls, v):
        """Validação básica de email"""
        if not v:
            raise ValueError('Email não pode ser vazio')
        
        pattern = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
        if not re.match(pattern, v):
            raise ValueError('Email inválido')
        
        return v

class PessoaCreate(PessoaBase):
    senha: str
    
    @field_validator('senha')
    @classmethod
    def validate_senha(cls, v):
        if len(v) < 6:
            raise ValueError('Senha deve ter pelo menos 6 caracteres')
        return v

class PessoaResponse(PessoaBase):
    id: str
    tipo: str
    
    class Config:
        from_attributes = True

class LoginData(BaseModel):
    email: str
    senha: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    user_id: Optional[str] = None

class ContaBase(BaseModel):
    tipo: TipoContaEnum  # Usar Enum

class ContaCreate(ContaBase):
    pass

class ContaResponse(BaseModel):
    numero: str
    saldo: float
    tipo: str  # String, não Enum, para resposta
    rendimento_mensal: Optional[float] = None
    taxa: Optional[float] = None
    
    class Config:
        from_attributes = True

class OperacaoBase(BaseModel):
    valor: float
    
    @field_validator('valor')
    @classmethod
    def validate_valor(cls, v):
        if v <= 0:
            raise ValueError('Valor deve ser maior que zero')
        return v

class DepositoRequest(OperacaoBase):
    pass

class SaqueRequest(OperacaoBase):
    pass

class TransferenciaRequest(OperacaoBase):
    conta_destino: str

class LogOperacaoResponse(BaseModel):
    id: str
    numero_conta: str
    cpf_pessoa_res: str
    data: datetime
    valor: float
    operacao: str
    
    class Config:
        from_attributes = True
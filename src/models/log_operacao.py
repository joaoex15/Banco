from sqlalchemy import Column, String, Float, DateTime, Enum as SqlEnum
from enum import Enum
from datetime import datetime
from database.database import Base

class TipoOperacao(Enum):
    DEPOSITO = "deposito"
    SAQUE = "saque"
    TRANSFERENCIA = "transferencia"

class LogOperacao(Base):
    __tablename__ = "logs_operacoes"

    id = Column(String, primary_key=True)
    numero_conta = Column(String, nullable=False)
    cpf_pessoa_res = Column(String, nullable=False)
    data = Column(DateTime, default=datetime.utcnow)
    valor = Column(Float, nullable=False)
    operacao = Column(SqlEnum(TipoOperacao), nullable=False)
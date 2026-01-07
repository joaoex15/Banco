from sqlalchemy import Column, String, Float, Enum as SqlEnum, ForeignKey
from sqlalchemy.orm import relationship
from enum import Enum
from database.database import Base

class TipoConta(Enum):
    CORRENTE = "corrente"    # Note: chave maiúscula, valor minúsculo
    POUPANCA = "poupanca"    # Isso é importante!

class Conta(Base):
    __tablename__ = "contas"

    numero = Column(String, primary_key=True)
    saldo = Column(Float, default=0.0)
    tipo = Column(SqlEnum(TipoConta), nullable=False)  # Usa o Enum
    rendimento_mensal = Column(Float)
    taxa = Column(Float)
    
    pessoa_id = Column(String, ForeignKey("pessoas.id"))
    
    pessoa_fisica = relationship("PessoaFisica", back_populates="contas")
    pessoa_juridica = relationship("PessoaJuridica", back_populates="contas")
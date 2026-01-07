from sqlalchemy import Column, String, ForeignKey
from sqlalchemy.orm import relationship
from models.pessoa import Pessoa

class PessoaFisica(Pessoa):
    __tablename__ = "pessoas_fisicas"

    id = Column(String, ForeignKey("pessoas.id"), primary_key=True)
    cpf = Column(String, unique=True, nullable=False)
    
    contas = relationship("Conta", back_populates="pessoa_fisica")

    __mapper_args__ = {
        "polymorphic_identity": "pf"
    }
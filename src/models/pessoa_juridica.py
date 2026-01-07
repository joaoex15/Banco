from sqlalchemy import Column, String, ForeignKey
from sqlalchemy.orm import relationship
from models.pessoa import Pessoa

class PessoaJuridica(Pessoa):
    __tablename__ = "pessoas_juridicas"

    id = Column(String, ForeignKey("pessoas.id"), primary_key=True)
    cnpj = Column(String, unique=True, nullable=False)
    
    contas = relationship("Conta", back_populates="pessoa_juridica")

    __mapper_args__ = {
        "polymorphic_identity": "pj"
    }
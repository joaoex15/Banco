from sqlalchemy import Column, String
from sqlalchemy.orm import declarative_base
from database.database import Base

class Pessoa(Base):
    __tablename__ = "pessoas"

    id = Column(String, primary_key=True)
    nome = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    senha = Column(String, nullable=False)
    tipo = Column(String)

    __mapper_args__ = {
        "polymorphic_on": tipo,
        "polymorphic_identity": "pessoa"
    }
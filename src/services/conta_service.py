from sqlalchemy.orm import Session
from sqlalchemy import select
from models.conta import Conta, TipoConta
from models.log_operacao import LogOperacao, TipoOperacao
import uuid

class ContaService:
    @staticmethod
    def criar_conta(db: Session, pessoa_id: str, tipo_conta: str):
        # Converter string para Enum - lidar com diferentes formatos
        tipo_lower = tipo_conta.lower()
        
        if tipo_lower == "corrente":
            tipo_enum = TipoConta.CORRENTE
        elif tipo_lower == "poupanca":
            tipo_enum = TipoConta.POUPANCA
        else:
            # Tentar mapear de outras formas
            tipo_mapping = {
                "CORRENTE": TipoConta.CORRENTE,
                "POUPANCA": TipoConta.POUPANCA,
                "corrente": TipoConta.CORRENTE,
                "poupanca": TipoConta.POUPANCA,
            }
            if tipo_conta in tipo_mapping:
                tipo_enum = tipo_mapping[tipo_conta]
            else:
                raise ValueError(f"Tipo de conta inválido: {tipo_conta}")
        
        # Configurar taxas/rendimentos
        rendimento_mensal = None
        taxa = None
        
        if tipo_enum == TipoConta.POUPANCA:
            rendimento_mensal = 0.5  # 0.5% ao mês
        elif tipo_enum == TipoConta.CORRENTE:
            taxa = 10.0  # Taxa mensal
        
        # Criar nova conta
        conta = Conta(
            numero=str(uuid.uuid4()),
            tipo=tipo_enum,  # Usar Enum
            rendimento_mensal=rendimento_mensal,
            taxa=taxa,
            pessoa_id=pessoa_id
        )
        
        db.add(conta)
        db.commit()
        db.refresh(conta)
        return conta
    
    @staticmethod
    def listar_contas(db: Session, pessoa_id: str):
        contas = db.execute(
            select(Conta).where(Conta.pessoa_id == pessoa_id)
        ).scalars().all()
        return contas
    
    @staticmethod
    def buscar_conta(db: Session, numero_conta: str, pessoa_id: str):
        return db.execute(
            select(Conta).where(
                Conta.numero == numero_conta,
                Conta.pessoa_id == pessoa_id
            )
        ).scalar_one_or_none()
    
    @staticmethod
    def registrar_operacao(
        db: Session,
        numero_conta: str,
        cpf_res: str,
        valor: float,
        operacao: TipoOperacao
    ):
        log = LogOperacao(
            id=str(uuid.uuid4()),
            numero_conta=numero_conta,
            cpf_pessoa_res=cpf_res,
            valor=valor,
            operacao=operacao
        )
        db.add(log)
        return log
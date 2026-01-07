from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select
from typing import List
from database.database import get_db
from auth.auth import get_current_user
from models.pessoa import Pessoa
from models.pessoa_fisica import PessoaFisica
from models.log_operacao import TipoOperacao
from schemas.schemas import (
    DepositoRequest, SaqueRequest, TransferenciaRequest,
    LogOperacaoResponse
)
from services.conta_service import ContaService

router = APIRouter(prefix="/operacoes", tags=["Operações"])

@router.post("/depositar/{numero_conta}")
def depositar(
    numero_conta: str,
    deposito: DepositoRequest,
    current_user: Pessoa = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Buscar conta
    conta = ContaService.buscar_conta(db, numero_conta, current_user.id)
    
    if not conta:
        raise HTTPException(status_code=404, detail="Conta não encontrada")
    
    # Atualizar saldo
    conta.saldo += deposito.valor
    
    # Registrar operação
    if isinstance(current_user, PessoaFisica):
        cpf_res = current_user.cpf
    else:
        cpf_res = "PJ_" + current_user.id
    
    ContaService.registrar_operacao(
        db, numero_conta, cpf_res, deposito.valor, TipoOperacao.DEPOSITO
    )
    
    db.commit()
    
    return {"mensagem": "Depósito realizado com sucesso", "novo_saldo": conta.saldo}

@router.post("/sacar/{numero_conta}")
def sacar(
    numero_conta: str,
    saque: SaqueRequest,
    current_user: Pessoa = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Buscar conta
    conta = ContaService.buscar_conta(db, numero_conta, current_user.id)
    
    if not conta:
        raise HTTPException(status_code=404, detail="Conta não encontrada")
    
    # Verificar saldo
    if conta.saldo < saque.valor:
        raise HTTPException(status_code=400, detail="Saldo insuficiente")
    
    # Atualizar saldo
    conta.saldo -= saque.valor
    
    # Registrar operação
    if isinstance(current_user, PessoaFisica):
        cpf_res = current_user.cpf
    else:
        cpf_res = "PJ_" + current_user.id
    
    ContaService.registrar_operacao(
        db, numero_conta, cpf_res, saque.valor, TipoOperacao.SAQUE
    )
    
    db.commit()
    
    return {"mensagem": "Saque realizado com sucesso", "novo_saldo": conta.saldo}

@router.post("/transferir/{numero_conta_origem}")
def transferir(
    numero_conta_origem: str,
    transferencia: TransferenciaRequest,
    current_user: Pessoa = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Buscar conta origem
    conta_origem = ContaService.buscar_conta(db, numero_conta_origem, current_user.id)
    
    if not conta_origem:
        raise HTTPException(status_code=404, detail="Conta origem não encontrada")
    
    # Verificar saldo
    if conta_origem.saldo < transferencia.valor:
        raise HTTPException(status_code=400, detail="Saldo insuficiente")
    
    # Buscar conta destino
    from models.conta import Conta
    conta_destino = db.execute(
        select(Conta).where(Conta.numero == transferencia.conta_destino)
    ).scalar_one_or_none()
    
    if not conta_destino:
        raise HTTPException(status_code=404, detail="Conta destino não encontrada")
    
    # Executar transferência
    conta_origem.saldo -= transferencia.valor
    conta_destino.saldo += transferencia.valor
    
    # Registrar operação
    if isinstance(current_user, PessoaFisica):
        cpf_res = current_user.cpf
    else:
        cpf_res = "PJ_" + current_user.id
    
    ContaService.registrar_operacao(
        db, numero_conta_origem, cpf_res, transferencia.valor, TipoOperacao.TRANSFERENCIA
    )
    
    db.commit()
    
    return {
        "mensagem": "Transferência realizada com sucesso",
        "novo_saldo_origem": conta_origem.saldo,
        "conta_destino": transferencia.conta_destino
    }

@router.get("/extrato/{numero_conta}", response_model=List[LogOperacaoResponse])
def ver_extrato(
    numero_conta: str,
    current_user: Pessoa = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Verificar se a conta pertence ao usuário
    conta = ContaService.buscar_conta(db, numero_conta, current_user.id)
    
    if not conta:
        raise HTTPException(status_code=404, detail="Conta não encontrada")
    
    # Buscar logs da conta
    from models.log_operacao import LogOperacao
    logs = db.execute(
        select(LogOperacao)
        .where(LogOperacao.numero_conta == numero_conta)
        .order_by(LogOperacao.data.desc())
    ).scalars().all()
    
    return logs
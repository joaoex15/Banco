import pytest
import requests
import uuid
from typing import Dict  # Adicione esta linha

def test_deposito_sucesso(base_url: str, headers_with_token: Dict, created_conta: Dict):
    """Teste de depósito com sucesso"""
    response = requests.post(
        f"{base_url}/operacoes/depositar/{created_conta['numero']}",
        json={"valor": 500.75},
        headers=headers_with_token
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "mensagem" in data
    assert data["mensagem"] == "Depósito realizado com sucesso"
    assert data["novo_saldo"] == 500.75

def test_deposito_valor_negativo(base_url: str, headers_with_token: Dict, created_conta: Dict):
    """Teste de depósito com valor negativo"""
    response = requests.post(
        f"{base_url}/operacoes/depositar/{created_conta['numero']}",
        json={"valor": -100.00},
        headers=headers_with_token
    )
    
    # Pode retornar 422 (validação) ou 400 (erro no servidor)
    assert response.status_code in [400, 422]

def test_saque_sucesso(base_url: str, headers_with_token: Dict, created_conta: Dict):
    """Teste de saque com sucesso"""
    # Primeiro faz um depósito
    requests.post(
        f"{base_url}/operacoes/depositar/{created_conta['numero']}",
        json={"valor": 1000.00},
        headers=headers_with_token
    )
    
    # Depois faz o saque
    response = requests.post(
        f"{base_url}/operacoes/sacar/{created_conta['numero']}",
        json={"valor": 300.00},
        headers=headers_with_token
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["mensagem"] == "Saque realizado com sucesso"
    assert data["novo_saldo"] == 700.00

def test_saque_saldo_insuficiente(base_url: str, headers_with_token: Dict, created_conta: Dict):
    """Teste de saque com saldo insuficiente"""
    response = requests.post(
        f"{base_url}/operacoes/sacar/{created_conta['numero']}",
        json={"valor": 1000.00},
        headers=headers_with_token
    )
    
    assert response.status_code == 400
    assert "Saldo insuficiente" in response.json()["detail"]

def test_transferencia_sucesso(base_url: str, headers_with_token: Dict):
    """Teste de transferência com sucesso"""
    # Criar duas contas
    conta1 = requests.post(
        f"{base_url}/contas/",
        json={"tipo": "corrente"},
        headers=headers_with_token
    ).json()
    
    conta2 = requests.post(
        f"{base_url}/contas/",
        json={"tipo": "corrente"},
        headers=headers_with_token
    ).json()
    
    # Depositar na conta origem
    requests.post(
        f"{base_url}/operacoes/depositar/{conta1['numero']}",
        json={"valor": 800.00},
        headers=headers_with_token
    )
    
    # Fazer transferência
    response = requests.post(
        f"{base_url}/operacoes/transferir/{conta1['numero']}",
        json={
            "valor": 250.50,
            "conta_destino": conta2["numero"]
        },
        headers=headers_with_token
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["mensagem"] == "Transferência realizada com sucesso"
    assert data["conta_destino"] == conta2["numero"]

def test_transferencia_conta_destino_inexistente(base_url: str, headers_with_token: Dict, created_conta: Dict):
    """Teste de transferência para conta destino inexistente"""
    # Depositar na conta origem
    requests.post(
        f"{base_url}/operacoes/depositar/{created_conta['numero']}",
        json={"valor": 500.00},
        headers=headers_with_token
    )
    
    # Tentar transferir para conta inexistente
    response = requests.post(
        f"{base_url}/operacoes/transferir/{created_conta['numero']}",
        json={
            "valor": 100.00,
            "conta_destino": "conta_que_nao_existe_123"
        },
        headers=headers_with_token
    )
    
    assert response.status_code == 404
    assert "Conta destino não encontrada" in response.json()["detail"]

def test_ver_extrato(base_url: str, headers_with_token: Dict, created_conta: Dict):
    """Teste de consulta de extrato"""
    # Fazer algumas operações
    requests.post(
        f"{base_url}/operacoes/depositar/{created_conta['numero']}",
        json={"valor": 1000.00},
        headers=headers_with_token
    )
    
    requests.post(
        f"{base_url}/operacoes/sacar/{created_conta['numero']}",
        json={"valor": 200.00},
        headers=headers_with_token
    )
    
    # Consultar extrato
    response = requests.get(
        f"{base_url}/operacoes/extrato/{created_conta['numero']}",
        headers=headers_with_token
    )
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 2
    
    # Verificar tipos de operações
    operacoes = [item["operacao"] for item in data]
    assert "deposito" in operacoes
    assert "saque" in operacoes
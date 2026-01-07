import pytest
import requests
from typing import Dict  # Adicione esta linha

def test_criar_conta_corrente(base_url: str, headers_with_token: Dict):
    """Teste de criação de conta corrente"""
    response = requests.post(
        f"{base_url}/contas/",
        json={"tipo": "corrente"},
        headers=headers_with_token
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "numero" in data
    assert data["tipo"] == "corrente"
    assert data["saldo"] == 0.0
    assert data["taxa"] == 10.0  # Taxa da conta corrente

def test_criar_conta_poupanca(base_url: str, headers_with_token: Dict):
    """Teste de criação de conta poupança"""
    response = requests.post(
        f"{base_url}/contas/",
        json={"tipo": "poupanca"},
        headers=headers_with_token
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["tipo"] == "poupanca"
    assert data["rendimento_mensal"] == 0.5  # Rendimento da poupança

def test_criar_conta_tipo_invalido(base_url: str, headers_with_token: Dict):
    """Teste de criação de conta com tipo inválido"""
    response = requests.post(
        f"{base_url}/contas/",
        json={"tipo": "tipo_invalido"},
        headers=headers_with_token
    )
    
    assert response.status_code == 422  # Unprocessable Entity

def test_listar_contas(base_url: str, headers_with_token: Dict, created_conta: Dict):
    """Teste de listagem de contas do usuário"""
    response = requests.get(
        f"{base_url}/contas/",
        headers=headers_with_token
    )
    
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1
    
    # Verificar se a conta criada está na lista
    contas_numeros = [conta["numero"] for conta in data]
    assert created_conta["numero"] in contas_numeros

def test_listar_contas_sem_autenticacao(base_url: str):
    """Teste de listagem de contas sem autenticação"""
    response = requests.get(f"{base_url}/contas/")
    
    assert response.status_code == 401  # Unauthorized

def test_get_me(base_url: str, headers_with_token: Dict, registered_user_pf: Dict):
    """Teste de obtenção dos dados do usuário atual"""
    response = requests.get(
        f"{base_url}/contas/me",
        headers=headers_with_token
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == registered_user_pf["id"]
    assert data["email"] == registered_user_pf["email"]
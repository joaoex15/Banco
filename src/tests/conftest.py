import pytest
import requests
import uuid
from typing import Dict, Generator  # Adicione os imports de typing

BASE_URL = "http://localhost:8000"

@pytest.fixture(scope="session")
def base_url() -> str:
    """Fixture para a URL base da API"""
    return BASE_URL

@pytest.fixture(scope="function")
def unique_email() -> str:
    """Fixture para gerar email único para cada teste"""
    return f"test_{uuid.uuid4().hex[:8]}@email.com"

@pytest.fixture(scope="function")
def unique_cpf() -> str:
    """Fixture para gerar CPF único para cada teste"""
    return f"{uuid.uuid4().int % 100000000000:011d}"

@pytest.fixture(scope="function")
def unique_cnpj() -> str:
    """Fixture para gerar CNPJ único para cada teste"""
    return f"{uuid.uuid4().int % 10000000000000:014d}"

@pytest.fixture(scope="function")
def test_user_pf(unique_email: str, unique_cpf: str) -> Dict:
    """Fixture com dados de um usuário pessoa física"""
    return {
        "nome": "João Silva Teste",
        "email": unique_email,
        "senha": "senha123",
        "cpf": unique_cpf
    }

@pytest.fixture(scope="function")
def test_user_pj(unique_email: str, unique_cnpj: str) -> Dict:
    """Fixture com dados de um usuário pessoa jurídica"""
    return {
        "nome": "Empresa Teste LTDA",
        "email": unique_email,
        "senha": "senha456",
        "cnpj": unique_cnpj
    }

@pytest.fixture(scope="function")
def registered_user_pf(base_url: str, test_user_pf: Dict) -> Dict:
    """Fixture que registra um usuário PF e retorna seus dados"""
    response = requests.post(
        f"{base_url}/auth/registrar/pf?cpf={test_user_pf['cpf']}",
        json={
            "nome": test_user_pf["nome"],
            "email": test_user_pf["email"],
            "senha": test_user_pf["senha"]
        }
    )
    assert response.status_code == 200
    return response.json()

@pytest.fixture(scope="function")
def auth_token_pf(base_url: str, registered_user_pf: Dict) -> str:
    """Fixture que faz login e retorna o token JWT"""
    response = requests.post(
        f"{base_url}/auth/login",
        data={
            "username": registered_user_pf["email"],
            "password": "senha123"
        }
    )
    assert response.status_code == 200
    return response.json()["access_token"]

@pytest.fixture(scope="function")
def headers_with_token(auth_token_pf: str) -> Dict[str, str]:
    """Fixture que retorna headers com token de autenticação"""
    return {"Authorization": f"Bearer {auth_token_pf}"}

@pytest.fixture(scope="function")
def created_conta(base_url: str, headers_with_token: Dict) -> Dict:
    """Fixture que cria uma conta e retorna seus dados"""
    response = requests.post(
        f"{base_url}/contas/",
        json={"tipo": "corrente"},
        headers=headers_with_token
    )
    assert response.status_code == 200
    return response.json()
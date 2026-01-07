import pytest
import requests
from typing import Dict  # Adicione esta linha

def test_health_check(base_url: str):
    """Teste de saúde da API"""
    response = requests.get(f"{base_url}/")
    assert response.status_code == 200
    assert "message" in response.json()

def test_registro_pessoa_fisica(base_url: str, test_user_pf: Dict):
    """Teste de registro de pessoa física"""
    response = requests.post(
        f"{base_url}/auth/registrar/pf?cpf={test_user_pf['cpf']}",
        json={
            "nome": test_user_pf["nome"],
            "email": test_user_pf["email"],
            "senha": test_user_pf["senha"]
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "id" in data
    assert data["email"] == test_user_pf["email"]
    assert data["nome"] == test_user_pf["nome"]
    assert data["tipo"] == "pf"

def test_registro_pessoa_fisica_email_duplicado(base_url: str, registered_user_pf: Dict):
    """Teste de tentativa de registro com email duplicado"""
    response = requests.post(
        f"{base_url}/auth/registrar/pf?cpf=11122233344",
        json={
            "nome": "Outro Nome",
            "email": registered_user_pf["email"],
            "senha": "outrasenha"
        }
    )
    
    assert response.status_code == 400
    assert "Email já registrado" in response.json()["detail"]

def test_registro_pessoa_juridica(base_url: str, test_user_pj: Dict):
    """Teste de registro de pessoa jurídica"""
    response = requests.post(
        f"{base_url}/auth/registrar/pj?cnpj={test_user_pj['cnpj']}",
        json={
            "nome": test_user_pj["nome"],
            "email": test_user_pj["email"],
            "senha": test_user_pj["senha"]
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "id" in data
    assert data["tipo"] == "pj"

def test_login_sucesso(base_url: str, registered_user_pf: Dict):
    """Teste de login com sucesso"""
    response = requests.post(
        f"{base_url}/auth/login",
        data={
            "username": registered_user_pf["email"],
            "password": "senha123"
        }
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

def test_login_credenciais_invalidas(base_url: str, registered_user_pf: Dict):
    """Teste de login com credenciais inválidas"""
    response = requests.post(
        f"{base_url}/auth/login",
        data={
            "username": registered_user_pf["email"],
            "password": "senha_errada"
        }
    )
    
    assert response.status_code == 401
    assert "Email ou senha incorretos" in response.json()["detail"]

def test_login_usuario_inexistente(base_url: str):
    """Teste de login com usuário que não existe"""
    response = requests.post(
        f"{base_url}/auth/login",
        data={
            "username": "usuario_que_nao_existe@email.com",
            "password": "qualquersenha"
        }
    )
    
    assert response.status_code == 401
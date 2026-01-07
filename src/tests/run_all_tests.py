#!/usr/bin/env python3
"""
Script para executar todos os testes da API bancária
"""

import subprocess
import sys
import os

def run_pytest():
    """Executa os testes usando pytest"""
    print("="*60)
    print("EXECUTANDO TESTES DA API BANCÁRIA")
    print("="*60)
    
    # Verificar se o servidor está rodando
    print("\n1. Verificando conexão com o servidor...")
    try:
        import requests
        response = requests.get("http://localhost:8000/", timeout=5)
        if response.status_code == 200:
            print("✅ Servidor está rodando")
        else:
            print(f"⚠️  Servidor retornou status {response.status_code}")
    except:
        print("❌ Servidor não está acessível")
        print("   Execute: uvicorn main:app --reload")
        return False
    
    # Executar testes
    print("\n2. Executando testes com pytest...")
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/", "-v", "--tb=short"],
        cwd=os.path.dirname(os.path.abspath(__file__))
    )
    
    return result.returncode == 0

def run_specific_test(test_file):
    """Executa um arquivo de teste específico"""
    print(f"\nExecutando testes de {test_file}...")
    result = subprocess.run(
        [sys.executable, "-m", "pytest", test_file, "-v"],
        cwd=os.path.dirname(os.path.abspath(__file__))
    )
    return result.returncode == 0

def run_simple_test():
    """Executa um teste simples sem pytest"""
    print("\n3. Executando teste simples...")
    try:
        import requests
        
        # Teste básico de conexão
        response = requests.get("http://localhost:8000/")
        print(f"✅ Health check: {response.status_code}")
        
        # Testar documentação
        response = requests.get("http://localhost:8000/docs")
        print(f"✅ Documentação: {response.status_code}")
        
        return True
    except Exception as e:
        print(f"❌ Erro no teste simples: {e}")
        return False

def main():
    """Função principal"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Executar testes da API Bancária")
    parser.add_argument("--test", help="Arquivo de teste específico para executar")
    parser.add_argument("--simple", action="store_true", help="Executar apenas teste simples")
    parser.add_argument("--no-pytest", action="store_true", help="Não executar pytest")
    
    args = parser.parse_args()
    
    if args.test:
        success = run_specific_test(args.test)
    elif args.simple:
        success = run_simple_test()
    else:
        if not args.no_pytest:
            success = run_pytest()
        else:
            success = run_simple_test()
    
    print("\n" + "="*60)
    if success:
        print("✅ TODOS OS TESTES PASSARAM!")
    else:
        print("❌ ALGUNS TESTES FALHARAM")
    print("="*60)
    
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
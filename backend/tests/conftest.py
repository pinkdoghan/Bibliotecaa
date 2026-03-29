"""
conftest.py — configurações globais de teste.

Substitui o CryptContext de bcrypt por uma versão com rounds=4 para
acelerar os testes de propriedade sem alterar o comportamento funcional.
"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from passlib.context import CryptContext
import routers.auth as auth_router

# Substitui o pwd_context do router por um com rounds baixos (mais rápido em testes)
auth_router.pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto", bcrypt__rounds=4)

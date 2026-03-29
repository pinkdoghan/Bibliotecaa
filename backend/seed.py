"""
Script de ingestão de dados para teste end-to-end.
Cria: 5 usuários, 30 livros, 20 clientes, 40 reservas.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

import requests
from datetime import date, timedelta
import random

BASE = "http://localhost:8000"

# ---------------------------------------------------------------------------
# Dados
# ---------------------------------------------------------------------------

USUARIOS = [
    {"nome": "Ana Julia",     "usuario": "anajulia",  "senha": "senha123"},
    {"nome": "Carlos Silva",  "usuario": "carlos",    "senha": "senha123"},
    {"nome": "Mariana Costa", "usuario": "mariana",   "senha": "senha123"},
    {"nome": "Pedro Alves",   "usuario": "pedro",     "senha": "senha123"},
    {"nome": "Lucia Ferreira","usuario": "lucia",     "senha": "senha123"},
]

LIVROS = [
    {"titulo": "Dom Casmurro",                  "autor": "Machado de Assis",    "corredor": "A1"},
    {"titulo": "O Cortiço",                     "autor": "Aluísio Azevedo",     "corredor": "A2"},
    {"titulo": "Iracema",                       "autor": "José de Alencar",     "corredor": "A3"},
    {"titulo": "Memórias Póstumas de Brás Cubas","autor": "Machado de Assis",   "corredor": "A1"},
    {"titulo": "Grande Sertão: Veredas",        "autor": "Guimarães Rosa",      "corredor": "B1"},
    {"titulo": "Vidas Secas",                   "autor": "Graciliano Ramos",    "corredor": "B2"},
    {"titulo": "O Guarani",                     "autor": "José de Alencar",     "corredor": "A3"},
    {"titulo": "Capitães da Areia",             "autor": "Jorge Amado",         "corredor": "B3"},
    {"titulo": "Gabriela, Cravo e Canela",      "autor": "Jorge Amado",         "corredor": "B3"},
    {"titulo": "A Moreninha",                   "autor": "Joaquim Manuel de Macedo", "corredor": "A4"},
    {"titulo": "O Ateneu",                      "autor": "Raul Pompeia",        "corredor": "A5"},
    {"titulo": "Quincas Borba",                 "autor": "Machado de Assis",    "corredor": "A1"},
    {"titulo": "Esaú e Jacó",                   "autor": "Machado de Assis",    "corredor": "A1"},
    {"titulo": "Sagarana",                      "autor": "Guimarães Rosa",      "corredor": "B1"},
    {"titulo": "Fogo Morto",                    "autor": "José Lins do Rego",   "corredor": "C1"},
    {"titulo": "Menino de Engenho",             "autor": "José Lins do Rego",   "corredor": "C1"},
    {"titulo": "A Hora da Estrela",             "autor": "Clarice Lispector",   "corredor": "C2"},
    {"titulo": "Perto do Coração Selvagem",     "autor": "Clarice Lispector",   "corredor": "C2"},
    {"titulo": "Macunaíma",                     "autor": "Mário de Andrade",    "corredor": "D1"},
    {"titulo": "Amar, Verbo Intransitivo",      "autor": "Mário de Andrade",    "corredor": "D1"},
    {"titulo": "O Quinze",                      "autor": "Rachel de Queiroz",   "corredor": "D2"},
    {"titulo": "Memorial de Maria Moura",       "autor": "Rachel de Queiroz",   "corredor": "D2"},
    {"titulo": "Morte e Vida Severina",         "autor": "João Cabral de Melo Neto", "corredor": "E1"},
    {"titulo": "Lavoura Arcaica",               "autor": "Raduan Nassar",       "corredor": "E2"},
    {"titulo": "Dois Irmãos",                   "autor": "Milton Hatoum",       "corredor": "E3"},
    {"titulo": "Relato de um Certo Oriente",    "autor": "Milton Hatoum",       "corredor": "E3"},
    {"titulo": "O Alquimista",                  "autor": "Paulo Coelho",        "corredor": "F1"},
    {"titulo": "Brida",                         "autor": "Paulo Coelho",        "corredor": "F1"},
    {"titulo": "Cidade de Deus",                "autor": "Paulo Lins",          "corredor": "F2"},
    {"titulo": "Estação Carandiru",             "autor": "Drauzio Varella",     "corredor": "F3"},
]

CLIENTES = [
    {"nome": "Roberto Mendes",    "cpf": "11122233344", "telefone": "11991110001"},
    {"nome": "Fernanda Lima",     "cpf": "22233344455", "telefone": "11991110002"},
    {"nome": "Gustavo Pereira",   "cpf": "33344455566", "telefone": "11991110003"},
    {"nome": "Beatriz Santos",    "cpf": "44455566677", "telefone": "11991110004"},
    {"nome": "Rafael Oliveira",   "cpf": "55566677788", "telefone": "11991110005"},
    {"nome": "Camila Rodrigues",  "cpf": "66677788899", "telefone": "11991110006"},
    {"nome": "Diego Nascimento",  "cpf": "77788899900", "telefone": "11991110007"},
    {"nome": "Juliana Carvalho",  "cpf": "88899900011", "telefone": "11991110008"},
    {"nome": "Thiago Martins",    "cpf": "99900011122", "telefone": "11991110009"},
    {"nome": "Larissa Souza",     "cpf": "10011122233", "telefone": "11991110010"},
    {"nome": "Bruno Almeida",     "cpf": "12233344456", "telefone": "11991110011"},
    {"nome": "Vanessa Costa",     "cpf": "23344455567", "telefone": "11991110012"},
    {"nome": "Leandro Ferreira",  "cpf": "34455566678", "telefone": "11991110013"},
    {"nome": "Priscila Gomes",    "cpf": "45566677789", "telefone": "11991110014"},
    {"nome": "Marcelo Ribeiro",   "cpf": "56677788890", "telefone": "11991110015"},
    {"nome": "Tatiana Barbosa",   "cpf": "67788899901", "telefone": "11991110016"},
    {"nome": "Fábio Araújo",      "cpf": "78899900012", "telefone": "11991110017"},
    {"nome": "Renata Cardoso",    "cpf": "89900011123", "telefone": "11991110018"},
    {"nome": "Henrique Teixeira", "cpf": "90011122234", "telefone": "11991110019"},
    {"nome": "Simone Vieira",     "cpf": "01122233345", "telefone": "11991110020"},
]

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def post(path, payload, token=None):
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    r = requests.post(f"{BASE}{path}", json=payload, headers=headers)
    return r

def get(path, token):
    r = requests.get(f"{BASE}{path}", headers={"Authorization": f"Bearer {token}"})
    return r

# ---------------------------------------------------------------------------
# Ingestão
# ---------------------------------------------------------------------------

print("=== Cadastrando usuários ===")
tokens = {}
for u in USUARIOS:
    r = post("/auth/register", u)
    if r.status_code == 201:
        print(f"  ✓ {u['usuario']} criado")
    elif r.status_code == 409:
        print(f"  ~ {u['usuario']} já existe")
    else:
        print(f"  ✗ {u['usuario']}: {r.status_code} {r.text}")

    r = post("/auth/login", {"usuario": u["usuario"], "senha": u["senha"]})
    if r.status_code == 200:
        tokens[u["usuario"]] = r.json()["access_token"]
        print(f"    → login OK")
    else:
        print(f"    → login FALHOU: {r.text}")

token_principal = tokens.get("anajulia")

print(f"\n=== Cadastrando {len(LIVROS)} livros ===")
livro_ids = []
for livro in LIVROS:
    r = post("/livros", livro, token_principal)
    if r.status_code == 201:
        livro_ids.append(r.json()["id"])
        print(f"  ✓ {livro['titulo']}")
    else:
        print(f"  ✗ {livro['titulo']}: {r.status_code} {r.text}")

print(f"\n=== Cadastrando {len(CLIENTES)} clientes ===")
cliente_ids = []
for cliente in CLIENTES:
    r = post("/clientes", cliente, token_principal)
    if r.status_code == 201:
        cliente_ids.append(r.json()["id"])
        print(f"  ✓ {cliente['nome']}")
    elif r.status_code == 409:
        print(f"  ~ {cliente['nome']} já existe")
    else:
        print(f"  ✗ {cliente['nome']}: {r.status_code} {r.text}")

print(f"\n=== Criando 40 reservas ===")
random.seed(42)
base_date = date(2025, 1, 1)
reservas_ok = 0
for i in range(40):
    livro_id = random.choice(livro_ids)
    cliente_id = random.choice(cliente_ids)
    token = random.choice(list(tokens.values()))
    data_reserva = base_date + timedelta(days=i * 3)
    data_devolucao = data_reserva + timedelta(days=random.randint(7, 30))
    payload = {
        "livro_id": livro_id,
        "cliente_id": cliente_id,
        "data_reserva": data_reserva.isoformat(),
        "data_devolucao": data_devolucao.isoformat(),
    }
    r = post("/reservas", payload, token)
    if r.status_code == 201:
        reservas_ok += 1
    else:
        print(f"  ✗ reserva {i+1}: {r.status_code} {r.text}")

print(f"  ✓ {reservas_ok}/40 reservas criadas")

print("\n=== Verificação final via GET ===")
r = get("/livros", token_principal)
print(f"  GET /livros    → {r.status_code}, total: {len(r.json())} livros")

r = get("/reservas", token_principal)
print(f"  GET /reservas  → {r.status_code}, total: {len(r.json())} reservas")
if r.status_code == 200 and r.json():
    sample = r.json()[0]
    print(f"  Exemplo: '{sample['titulo_livro']}' → {sample['nome_cliente']} ({sample['data_reserva']} a {sample['data_devolucao']})")

print("\n=== Ingestão concluída ===")

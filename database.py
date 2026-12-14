import os
from pymongo import MongoClient

# Configuracoes do banco de dados
MONGO_URI = os.getenv(
    "MONGO_URI",
    "mongodb://localhost:27017/"
)

DATABASE_NAME = "helpdesk_nosql"

# Cliente MongoDB
cliente = MongoClient(
    MONGO_URI,
    serverSelectionTimeoutMS=5000
)

# Banco de dados
banco = cliente[DATABASE_NAME]

# Colecoes
chamados = banco["chamados"]
tecnicos = banco["tecnicos"]


def testar_conexao():
    """Verifica a comunicacao com o MongoDB."""
    return cliente.admin.command("ping")
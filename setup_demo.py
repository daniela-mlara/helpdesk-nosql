"""Inicialização não destrutiva para um MongoDB local de demonstração."""
from database import MONGO_URI, chamados, tecnicos, testar_conexao
from tecnicos import configurar_indice_tecnicos

if __name__ == "__main__":
    if MONGO_URI not in ("mongodb://localhost:27017/", "mongodb://127.0.0.1:27017/"):
        raise SystemExit("Use somente o MongoDB local de demonstração.")

    testar_conexao()
    chamados.create_index("numero", unique=True)
    configurar_indice_tecnicos()
    tecnicos.update_one(
        {"email": "carlos@example.com"},
        {"$setOnInsert": {
            "nome": "Carlos (técnico fictício)",
            "email": "carlos@example.com",
            "especialidades": ["Rede e conectividade", "Hardware", "Periféricos"],
            "ativo": True
        }},
        upsert=True
    )
    print("Índices configurados e técnico de demonstração disponível.")

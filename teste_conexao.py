from pymongo import MongoClient
from pymongo.errors import PyMongoError

try:
    # Conexao com o servidor MongoDB
    with MongoClient(
        "mongodb://localhost:27017/",
        serverSelectionTimeoutMS=5000
    ) as cliente:

        # Teste de comunicacao com o servidor
        cliente.admin.command("ping")

        print("Conexao com MongoDB realizada com sucesso!")

        # Selecionar o banco de dados
        banco = cliente["helpdesk_nosql"]

        # Selecionar as colecoes
        chamados = banco["chamados"]
        tecnicos = banco["tecnicos"]

        # Contar os documentos
        total_chamados = chamados.count_documents({})
        total_tecnicos = tecnicos.count_documents({})

        print("\nBanco de dados:", banco.name)
        print("Colecoes:", banco.list_collection_names())
        print("Total de chamados:", total_chamados)
        print("Total de tecnicos:", total_tecnicos)

        # Consultar um chamado
        chamado = chamados.find_one({"numero": "CH-0001"})

        if chamado:
            print("\nCHAMADO LOCALIZADO")
            print("Numero:", chamado["numero"])
            print("Titulo:", chamado["titulo"])
            print("Status:", chamado["status"])
            print("Prioridade:", chamado["prioridade"])
        else:
            print("Chamado nao encontrado.")

except PyMongoError as erro:
    print("Erro ao conectar ou consultar o MongoDB:")
    print(erro)
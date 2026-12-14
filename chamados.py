from datetime import datetime, timezone
from bson import ObjectId
from pymongo.errors import DuplicateKeyError
from database import chamados, tecnicos


# Categorias permitidas
CATEGORIAS = [
    "Rede e conectividade",
    "Hardware",
    "Software",
    "Periféricos",
    "Segurança da informação",
    "Acesso e permissões",
    "Outros"
]

# Prioridades permitidas
PRIORIDADES = [
    "Baixa",
    "Média",
    "Alta",
    "Crítica"
]

# Status permitidos
STATUS = [
    "Aberto",
    "Em atendimento",
    "Aguardando",
    "Resolvido"
]


def gerar_numero():
    """Gera o próximo número de chamado."""

    numeros = [
        int(doc["numero"].split("-")[1])
        for doc in chamados.find({}, {"numero": 1})
    ]

    proximo = max(numeros, default=0) + 1

    return f"CH-{proximo:04d}"


def criar_chamado(
    titulo,
    descricao,
    solicitante,
    setor,
    categoria,
    detalhes
):
    """Registra um novo chamado sem prioridade."""

    if not all(
        campo.strip()
        for campo in [titulo, descricao, solicitante, setor]
    ):
        raise ValueError("Preencha todos os campos obrigatórios.")

    if categoria not in CATEGORIAS:
        raise ValueError("Categoria inválida.")

    if not isinstance(detalhes, dict):
        raise ValueError("Os detalhes devem ser um objeto.")

    agora = datetime.now(timezone.utc)

    documento = {
        "titulo": titulo.strip(),
        "descricao": descricao.strip(),
        "solicitante": solicitante.strip(),
        "setor": setor.strip(),
        "categoria": categoria,
        "prioridade": None,
        "status": "Aberto",
        "data_abertura": agora,
        "data_atualizacao": agora,
        "data_encerramento": None,
        "tecnico_id": None,
        "detalhes": detalhes,
        "historico": [
            {
                "data": agora,
                "acao": "Abertura do chamado",
                "responsavel": solicitante.strip()
            }
        ],
        "solucao": None
    }

    # O índice exclusivo impede números duplicados.
    for tentativa in range(5):
        documento["numero"] = gerar_numero()

        try:
            chamados.insert_one(documento)
            return documento["numero"]

        except DuplicateKeyError:
            documento.pop("_id", None)

    raise RuntimeError(
        "Não foi possível gerar um número exclusivo."
    )


def listar_chamados(
    status=None,
    categoria=None,
    prioridade=None
):
    """Lista chamados conforme os filtros informados."""

    filtro = {}

    if status:
        filtro["status"] = status

    if categoria:
        filtro["categoria"] = categoria

    if prioridade == "Não definida":
        filtro["prioridade"] = None

    elif prioridade:
        filtro["prioridade"] = prioridade

    return list(
        chamados.find(filtro).sort("data_abertura", -1)
    )


def buscar_chamado(numero):
    """Localiza um chamado pelo número."""

    return chamados.find_one(
        {"numero": numero.strip().upper()}
    )


def editar_chamado(numero, titulo, descricao, detalhes):
    """Corrige informações antes da triagem."""

    if not titulo.strip() or not descricao.strip():
        raise ValueError("Título e descrição são obrigatórios.")

    if not isinstance(detalhes, dict):
        raise ValueError("Detalhes inválidos.")

    chamado = buscar_chamado(numero)

    if not chamado:
        raise ValueError("Chamado não encontrado.")

    agora = datetime.now(timezone.utc)

    resultado = chamados.update_one(
        {
            "_id": chamado["_id"],
            "status": "Aberto",
            "prioridade": None,
            "tecnico_id": None
        },
        {
            "$set": {
                "titulo": titulo.strip(),
                "descricao": descricao.strip(),
                "detalhes": detalhes,
                "data_atualizacao": agora
            },
            "$push": {
                "historico": {
                    "data": agora,
                    "acao": "Informações do chamado atualizadas",
                    "responsavel": chamado["solicitante"]
                }
            }
        }
    )

    return resultado.modified_count == 1


def realizar_triagem(
    numero,
    tecnico_id,
    prioridade,
    observacao=""
):
    """Atribui um técnico e inicia o atendimento."""

    if prioridade not in PRIORIDADES:
        raise ValueError("Prioridade inválida.")

    tecnico = tecnicos.find_one({
        "_id": ObjectId(tecnico_id),
        "ativo": True
    })

    if not tecnico:
        raise ValueError("Técnico inexistente ou inativo.")

    agora = datetime.now(timezone.utc)

    resultado = chamados.update_one(
        {
            "numero": numero.strip().upper(),
            "status": "Aberto",
            "prioridade": None,
            "tecnico_id": None
        },
        {
            "$set": {
                "prioridade": prioridade,
                "status": "Em atendimento",
                "tecnico_id": tecnico["_id"],
                "data_atualizacao": agora
            },
            "$push": {
                "historico": {
                    "data": agora,
                    "acao": "Triagem realizada e atendimento iniciado",
                    "responsavel": tecnico["nome"],
                    "prioridade_anterior": None,
                    "prioridade_nova": prioridade,
                    "status_anterior": "Aberto",
                    "status_novo": "Em atendimento",
                    "observacao": observacao.strip()
                }
            }
        }
    )

    return resultado.modified_count == 1


def atualizar_status(
    numero,
    tecnico_id,
    novo_status,
    observacao="",
    solucao="",
    nova_prioridade=None
):
    """Atualiza o atendimento e registra o histórico."""

    chamado = buscar_chamado(numero)

    if not chamado:
        raise ValueError("Chamado não encontrado.")

    tecnico = tecnicos.find_one({
        "_id": ObjectId(tecnico_id),
        "ativo": True
    })

    if not tecnico:
        raise ValueError("Técnico inexistente ou inativo.")

    if chamado.get("tecnico_id") != tecnico["_id"]:
        raise ValueError("Técnico não responsável pelo chamado.")

    transicoes = {
        "Em atendimento": [
            "Em atendimento",
            "Aguardando",
            "Resolvido"
        ],
        "Aguardando": [
            "Aguardando",
            "Em atendimento",
            "Resolvido"
        ]
    }

    status_anterior = chamado["status"]

    if novo_status not in transicoes.get(status_anterior, []):
        raise ValueError("Alteração de status não permitida.")

    if novo_status == "Resolvido" and not solucao.strip():
        raise ValueError("Informe a solução do chamado.")

    prioridade = chamado.get("prioridade")

    if nova_prioridade is not None:
        if nova_prioridade not in PRIORIDADES:
            raise ValueError("Prioridade inválida.")

        prioridade = nova_prioridade

    agora = datetime.now(timezone.utc)

    campos = {
        "status": novo_status,
        "prioridade": prioridade,
        "data_atualizacao": agora
    }

    if novo_status == "Resolvido":
        campos["solucao"] = solucao.strip()
        campos["data_encerramento"] = agora

    resultado = chamados.update_one(
        {
            "_id": chamado["_id"],
            "tecnico_id": tecnico["_id"],
            "status": status_anterior,
            "data_atualizacao": chamado["data_atualizacao"]
        },
        {
            "$set": campos,
            "$push": {
                "historico": {
                    "data": agora,
                    "acao": "Atualização do atendimento",
                    "responsavel": tecnico["nome"],
                    "status_anterior": status_anterior,
                    "status_novo": novo_status,
                    "prioridade_anterior": chamado["prioridade"],
                    "prioridade_nova": prioridade,
                    "observacao": observacao.strip(),
                    "solucao": solucao.strip()
                }
            }
        }
    )

    return resultado.modified_count == 1


def excluir_chamado(numero, confirmar=False):
    """Exclui somente chamados ainda não triados."""

    if not confirmar:
        raise ValueError("Confirme a exclusão do chamado.")

    resultado = chamados.delete_one({
        "numero": numero.strip().upper(),
        "status": "Aberto",
        "prioridade": None,
        "tecnico_id": None
    })

    return resultado.deleted_count == 1
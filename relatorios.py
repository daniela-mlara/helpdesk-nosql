from database import chamados, tecnicos


def resumo_geral():
    """Retorna os principais indicadores do sistema."""

    return {
        "total": chamados.count_documents({}),
        "abertos": chamados.count_documents({
            "status": "Aberto"
        }),
        "em_atendimento": chamados.count_documents({
            "status": "Em atendimento"
        }),
        "aguardando": chamados.count_documents({
            "status": "Aguardando"
        }),
        "resolvidos": chamados.count_documents({
            "status": "Resolvido"
        }),
        "sem_prioridade": chamados.count_documents({
            "prioridade": None
        }),
        "tecnicos_ativos": tecnicos.count_documents({
            "ativo": True
        })
    }


def chamados_por_status():
    """Agrupa os chamados por status."""

    pipeline = [
        {
            "$group": {
                "_id": "$status",
                "total": {"$sum": 1}
            }
        },
        {
            "$sort": {"total": -1}
        }
    ]

    return list(chamados.aggregate(pipeline))


def chamados_por_categoria():
    """Agrupa os chamados por categoria."""

    pipeline = [
        {
            "$group": {
                "_id": "$categoria",
                "total": {"$sum": 1}
            }
        },
        {
            "$sort": {"total": -1, "_id": 1}
        }
    ]

    return list(chamados.aggregate(pipeline))


def chamados_por_prioridade():
    """Agrupa os chamados por prioridade."""

    pipeline = [
        {
            "$group": {
                "_id": {
                    "$ifNull": [
                        "$prioridade",
                        "Não definida"
                    ]
                },
                "total": {"$sum": 1}
            }
        },
        {
            "$sort": {"total": -1}
        }
    ]

    return list(chamados.aggregate(pipeline))


def chamados_por_tecnico():
    """Agrupa os chamados por técnico responsável."""

    pipeline = [
        {
            "$match": {
                "tecnico_id": {
                    "$type": "objectId"
                }
            }
        },
        {
            "$group": {
                "_id": "$tecnico_id",
                "total": {"$sum": 1}
            }
        },
        {
            "$lookup": {
                "from": "tecnicos",
                "localField": "_id",
                "foreignField": "_id",
                "as": "tecnico"
            }
        },
        {
            "$project": {
                "_id": 0,
                "tecnico": {
                    "$ifNull": [
                        {
                            "$arrayElemAt": [
                                "$tecnico.nome", 0
                            ]
                        },
                        "Técnico não localizado"
                    ]
                },
                "total": 1
            }
        },
        {
            "$sort": {"total": -1}
        }
    ]

    return list(chamados.aggregate(pipeline))
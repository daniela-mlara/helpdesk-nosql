from bson import ObjectId
from pymongo.errors import DuplicateKeyError
from database import tecnicos
from chamados import CATEGORIAS


def configurar_indice_tecnicos():
    """Impede o cadastro de e-mails duplicados."""

    return tecnicos.create_index(
        "email",
        unique=True,
        name="idx_email_unique"
    )


def listar_tecnicos(apenas_ativos=True):
    """Lista os profissionais cadastrados."""

    filtro = {"ativo": True} if apenas_ativos else {}

    return list(
        tecnicos.find(filtro).sort("nome", 1)
    )


def buscar_tecnico(tecnico_id):
    """Localiza um técnico pelo identificador."""

    if not ObjectId.is_valid(tecnico_id):
        return None

    return tecnicos.find_one({
        "_id": ObjectId(tecnico_id)
    })


def cadastrar_tecnico(nome, email, especialidades):
    """Cadastra um novo profissional de suporte."""

    nome = nome.strip()
    email = email.strip().lower()

    if not nome or not email:
        raise ValueError("Nome e e-mail são obrigatórios.")

    if email.count("@") != 1:
        raise ValueError("Informe um e-mail válido.")

    usuario, dominio = email.split("@")

    if not usuario or "." not in dominio:
        raise ValueError("Informe um e-mail válido.")

    if not especialidades:
        raise ValueError("Selecione pelo menos uma especialidade.")

    if any(
        item not in CATEGORIAS
        for item in especialidades
    ):
        raise ValueError("Especialidade inválida.")

    documento = {
        "nome": nome,
        "email": email,
        "especialidades": list(dict.fromkeys(especialidades)),
        "ativo": True
    }

    configurar_indice_tecnicos()

    try:
        resultado = tecnicos.insert_one(documento)

        return resultado.inserted_id

    except DuplicateKeyError:
        raise ValueError("Este e-mail já está cadastrado.")
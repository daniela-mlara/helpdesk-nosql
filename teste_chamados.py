from chamados import (
    criar_chamado,
    buscar_chamado,
    editar_chamado,
    excluir_chamado,
    realizar_triagem,
    atualizar_status
)

from database import chamados, tecnicos


print("=" * 50)
print("HELPDESK NOSQL - TESTES FUNCIONAIS")
print("=" * 50)

# TESTE 1 - Cadastro de chamado
numero = criar_chamado(
    titulo="Teste funcional - Impressora",
    descricao="Impressora não reconhecida.",
    solicitante="Usuário Teste",
    setor="Administrativo",
    categoria="Periféricos",
    detalhes={
        "tipo_periferico": "Impressora",
        "tipo_conexao": "USB"
    }
)

chamado = buscar_chamado(numero)

assert chamado is not None
assert chamado["status"] == "Aberto"
assert chamado["prioridade"] is None
assert chamado["tecnico_id"] is None

print(f"\nT11 - Cadastro: APROVADO ({numero})")
print("Prioridade inicial: Não definida")


# TESTE 2 - Edição de chamado
resultado = editar_chamado(
    numero=numero,
    titulo="Teste funcional - Impressora USB",
    descricao="Impressora USB não reconhecida.",
    detalhes={
        "tipo_periferico": "Impressora",
        "tipo_conexao": "USB",
        "fabricante": "Epson"
    }
)

assert resultado is True

chamado = buscar_chamado(numero)

assert chamado["detalhes"]["fabricante"] == "Epson"
assert len(chamado["historico"]) == 2

print("\nT12 - Edição: APROVADO")


# TESTE 3 - Exclusão sem confirmação
try:
    excluir_chamado(numero, confirmar=False)
except ValueError:
    print("\nT13 - Bloqueio sem confirmação: APROVADO")
else:
    raise AssertionError("A exclusão deveria ser bloqueada.")

assert buscar_chamado(numero) is not None


# TESTE 4 - Exclusão com confirmação
assert excluir_chamado(numero, confirmar=True) is True
assert buscar_chamado(numero) is None

print("\nT14 - Exclusão com confirmação: APROVADO")


# TESTE 5 - Criar chamado para triagem
numero = criar_chamado(
    titulo="Teste funcional - Falha de rede",
    descricao="Computador sem conexão com a rede.",
    solicitante="Usuário Teste",
    setor="Administrativo",
    categoria="Rede e conectividade",
    detalhes={
        "tipo_conexao": "Ethernet"
    }
)

tecnico = tecnicos.find_one({
    "email": "carlos@example.com",
    "ativo": True
})

assert tecnico is not None

resultado = realizar_triagem(
    numero=numero,
    tecnico_id=tecnico["_id"],
    prioridade="Alta",
    observacao="Falha de conectividade identificada."
)

assert resultado is True

chamado = buscar_chamado(numero)

assert chamado["prioridade"] == "Alta"
assert chamado["status"] == "Em atendimento"
assert chamado["tecnico_id"] == tecnico["_id"]
assert len(chamado["historico"]) == 2

print("\nT15 - Triagem técnica: APROVADO")


# TESTE 6 - Encerramento sem solução
try:
    atualizar_status(
        numero=numero,
        tecnico_id=tecnico["_id"],
        novo_status="Resolvido"
    )
except ValueError:
    print("\nT16 - Bloqueio de encerramento sem solução: APROVADO")
else:
    raise AssertionError("A solução deveria ser obrigatória.")

assert buscar_chamado(numero)["status"] == "Em atendimento"


# TESTE 7 - Encerramento com solução
resultado = atualizar_status(
    numero=numero,
    tecnico_id=tecnico["_id"],
    novo_status="Resolvido",
    observacao="Conexão restabelecida.",
    solucao="Substituição do cabo de rede defeituoso."
)

assert resultado is True

chamado = buscar_chamado(numero)

assert chamado["status"] == "Resolvido"
assert chamado["data_encerramento"] is not None
assert chamado["solucao"] != ""
assert len(chamado["historico"]) == 3

print("\nT17 - Encerramento do chamado: APROVADO")


print("\n" + "=" * 50)
print("TODOS OS 7 TESTES FORAM APROVADOS!")
print("=" * 50)

print("\nTotal de chamados:", chamados.count_documents({}))
print("Chamado resolvido no teste:", numero)
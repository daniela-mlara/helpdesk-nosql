import streamlit as st
import pandas as pd
from pymongo.errors import PyMongoError

from database import testar_conexao

from chamados import (
    CATEGORIAS,
    PRIORIDADES,
    STATUS,
    criar_chamado,
    listar_chamados,
    buscar_chamado,
    editar_chamado,
    excluir_chamado,
    realizar_triagem,
    atualizar_status
)

from tecnicos import listar_tecnicos, buscar_tecnico

from relatorios import (
    resumo_geral,
    chamados_por_status,
    chamados_por_categoria,
    chamados_por_prioridade,
    chamados_por_tecnico
)


# CONFIGURAÇÃO DA PÁGINA

st.set_page_config(
    page_title="HelpDesk NoSQL",
    page_icon="🎧",
    layout="wide"
)


# CAMPOS ESPECÍFICOS POR CATEGORIA

CAMPOS_DETALHES = {
    "Rede e conectividade": {
        "tipo_conexao": "Tipo de conexão",
        "endereco_ip": "Endereço IP",
        "modelo_roteador": "Modelo do roteador"
    },
    "Hardware": {
        "equipamento": "Equipamento",
        "componente": "Componente",
        "fabricante": "Fabricante",
        "modelo": "Modelo"
    },
    "Software": {
        "nome_software": "Nome do software",
        "versao": "Versão",
        "sistema_operacional": "Sistema operacional",
        "codigo_erro": "Código do erro"
    },
    "Periféricos": {
        "tipo_periferico": "Tipo de periférico",
        "fabricante": "Fabricante",
        "modelo": "Modelo",
        "tipo_conexao": "Tipo de conexão"
    },
    "Segurança da informação": {
        "tipo_incidente": "Tipo de incidente",
        "equipamento_afetado": "Equipamento afetado",
        "ameaca_identificada": "Ameaça identificada"
    },
    "Acesso e permissões": {
        "sistema": "Sistema",
        "tipo_solicitacao": "Tipo de solicitação",
        "perfil_acesso": "Perfil de acesso"
    },
    "Outros": {
        "informacoes_complementares": "Informações complementares"
    }
}


# FUNÇÕES AUXILIARES

def formatar_data(data):
    if data is None:
        return "Não informada"

    return data.strftime("%d/%m/%Y às %H:%M UTC")


def nome_tecnico(tecnico_id):
    if tecnico_id is None:
        return "Não atribuído"

    tecnico = buscar_tecnico(tecnico_id)

    if tecnico:
        return tecnico["nome"]

    return "Técnico não localizado"


def mensagem_sucesso(mensagem):
    st.session_state["mensagem"] = mensagem
    st.rerun()


def formulario_detalhes(categoria, valores=None, prefixo="novo"):
    valores = valores or {}
    detalhes = dict(valores)

    st.markdown("#### Informações específicas")

    for campo, rotulo in CAMPOS_DETALHES[categoria].items():
        valor = st.text_input(
            rotulo,
            value=str(valores.get(campo, "") or ""),
            key=f"{prefixo}_{campo}"
        )

        if valor.strip():
            detalhes[campo] = valor.strip()
        else:
            detalhes.pop(campo, None)

    return detalhes


def apresentar_chamado(chamado):

    st.subheader(
        f"{chamado['numero']} — {chamado['titulo']}"
    )

    c1, c2, c3 = st.columns(3)

    c1.metric("Status", chamado["status"])
    c2.metric(
        "Prioridade",
        chamado["prioridade"] or "Não definida"
    )
    c3.metric(
        "Responsável",
        nome_tecnico(chamado.get("tecnico_id"))
    )

    st.write("**Solicitante:**", chamado["solicitante"])
    st.write("**Setor:**", chamado["setor"])
    st.write("**Categoria:**", chamado["categoria"])

    st.write(
        "**Abertura:**",
        formatar_data(chamado["data_abertura"])
    )

    st.write(
        "**Última atualização:**",
        formatar_data(chamado["data_atualizacao"])
    )

    st.markdown("#### Descrição")
    st.write(chamado["descricao"])

    with st.expander("Detalhes específicos"):
        st.json(chamado.get("detalhes", {}))

    if chamado.get("solucao"):
        st.markdown("#### Solução registrada")
        st.success(chamado["solucao"])

        st.write(
            "**Encerramento:**",
            formatar_data(chamado.get("data_encerramento"))
        )

    with st.expander("Histórico de atendimento"):

        for evento in reversed(chamado.get("historico", [])):

            st.markdown(f"**{evento['acao']}**")

            st.caption(
                f"{formatar_data(evento['data'])} | "
                f"{evento['responsavel']}"
            )

            if evento.get("status_novo"):
                st.write(
                    "Novo status:",
                    evento["status_novo"]
                )

            if evento.get("prioridade_nova"):
                st.write(
                    "Prioridade:",
                    evento["prioridade_nova"]
                )

            if evento.get("observacao"):
                st.write(evento["observacao"])

            if evento.get("solucao"):
                st.write("Solução:", evento["solucao"])

            st.divider()


def tabela_chamados(registros):

    if not registros:
        st.info("Nenhum chamado encontrado.")
        return

    dados = []

    for chamado in registros:
        dados.append({
            "Número": chamado["numero"],
            "Título": chamado["titulo"],
            "Solicitante": chamado["solicitante"],
            "Categoria": chamado["categoria"],
            "Status": chamado["status"],
            "Prioridade": chamado["prioridade"] or "Não definida",
            "Técnico": nome_tecnico(chamado.get("tecnico_id"))
        })

    st.dataframe(
        pd.DataFrame(dados),
        hide_index=True
    )


def grafico_barras(dados, campo="_id"):

    if not dados:
        st.info("Nenhum dado disponível.")
        return

    dataframe = pd.DataFrame(dados)

    dataframe = dataframe.rename(columns={
        campo: "Classificação",
        "total": "Chamados"
    })

    st.bar_chart(
        dataframe.set_index("Classificação")["Chamados"]
    )


# PORTAL DO SOLICITANTE

def portal_solicitante():

    st.header("👤 Portal do solicitante")

    opcao = st.radio(
        "Selecione uma operação",
        ["Abrir chamado", "Acompanhar chamado"],
        horizontal=True
    )

    if opcao == "Abrir chamado":

        st.subheader("Nova solicitação de suporte")

        categoria = st.selectbox(
            "Categoria do problema",
            CATEGORIAS
        )

        with st.form("novo_chamado"):

            c1, c2 = st.columns(2)

            solicitante = c1.text_input("Nome do solicitante")
            setor = c2.text_input("Setor")

            titulo = st.text_input("Título do chamado")

            descricao = st.text_area(
                "Descrição detalhada do problema"
            )

            detalhes = formulario_detalhes(categoria)

            st.info(
                "A prioridade será definida pelo técnico "
                "responsável durante a triagem."
            )

            enviar = st.form_submit_button(
                "Registrar chamado",
                type="primary"
            )

        if enviar:

            try:
                numero = criar_chamado(
                    titulo,
                    descricao,
                    solicitante,
                    setor,
                    categoria,
                    detalhes
                )

                mensagem_sucesso(
                    f"Chamado {numero} registrado com sucesso! "
                    "Guarde esse número para acompanhamento."
                )

            except (ValueError, RuntimeError, PyMongoError) as erro:
                st.error(str(erro))

    else:

        st.subheader("Consultar solicitação")

        numero = st.text_input(
            "Número do chamado",
            placeholder="CH-0001"
        )

        if numero.strip():

            chamado = buscar_chamado(numero)

            if not chamado:
                st.warning("Chamado não encontrado.")
                return

            apresentar_chamado(chamado)

            pode_editar = (
                chamado["status"] == "Aberto"
                and chamado["prioridade"] is None
                and chamado.get("tecnico_id") is None
            )

            if pode_editar:

                with st.expander("Editar chamado"):

                    with st.form(
                        f"editar_{chamado['numero']}"
                    ):

                        titulo = st.text_input(
                            "Título",
                            value=chamado["titulo"]
                        )

                        descricao = st.text_area(
                            "Descrição",
                            value=chamado["descricao"]
                        )

                        detalhes = formulario_detalhes(
                            chamado["categoria"],
                            chamado.get("detalhes", {}),
                            prefixo=f"editar_{chamado['numero']}"
                        )

                        salvar = st.form_submit_button(
                            "Salvar alterações"
                        )

                    if salvar:

                        try:
                            resultado = editar_chamado(
                                chamado["numero"],
                                titulo,
                                descricao,
                                detalhes
                            )

                            if resultado:
                                mensagem_sucesso(
                                    "Chamado atualizado com sucesso."
                                )
                            else:
                                st.warning(
                                    "Não foi possível atualizar o chamado."
                                )

                        except (ValueError, PyMongoError) as erro:
                            st.error(str(erro))

                with st.expander("Excluir chamado"):

                    st.warning(
                        "A exclusão é permanente."
                    )

                    confirmar = st.checkbox(
                        "Confirmo a exclusão do chamado",
                        key=f"confirmar_{chamado['numero']}"
                    )

                    if st.button(
                        "Excluir chamado",
                        disabled=not confirmar
                    ):

                        try:
                            resultado = excluir_chamado(
                                chamado["numero"],
                                confirmar=confirmar
                            )

                            if resultado:
                                mensagem_sucesso(
                                    "Chamado excluído com sucesso."
                                )
                            else:
                                st.warning(
                                    "Não foi possível excluir o chamado."
                                )

                        except (ValueError, PyMongoError) as erro:
                            st.error(str(erro))


# PORTAL DO TÉCNICO

def portal_tecnico():

    st.header("🛠️ Portal do técnico")

    profissionais = listar_tecnicos()

    if not profissionais:
        st.warning("Nenhum técnico ativo cadastrado.")
        return

    mapa_tecnicos = {
        str(t["_id"]): t
        for t in profissionais
    }

    tecnico_id = st.selectbox(
        "Identificação do técnico",
        options=list(mapa_tecnicos.keys()),
        format_func=lambda identificador:
            mapa_tecnicos[identificador]["nome"]
    )

    tecnico = mapa_tecnicos[tecnico_id]

    st.caption(
        "Especialidades: "
        + ", ".join(tecnico["especialidades"])
    )

    aba1, aba2, aba3 = st.tabs([
        "Fila de triagem",
        "Meus atendimentos",
        "Todos os chamados"
    ])

    with aba1:

        abertos = listar_chamados(status="Aberto")

        st.subheader("Chamados aguardando triagem")

        if not abertos:
            st.info("Nenhum chamado aguardando triagem.")

        else:

            tabela_chamados(abertos)

            mapa_abertos = {
                c["numero"]: c for c in abertos
            }

            numero = st.selectbox(
                "Selecione um chamado para triagem",
                list(mapa_abertos.keys()),
                format_func=lambda n:
                    f"{n} - {mapa_abertos[n]['titulo']}"
            )

            chamado = mapa_abertos[numero]

            apresentar_chamado(chamado)

            with st.form(f"triagem_{numero}"):

                st.markdown("#### Classificação técnica")

                prioridade = st.selectbox(
                    "Definir prioridade",
                    PRIORIDADES,
                    index=None,
                    placeholder="Selecione a prioridade"
                )

                st.caption(
                    "Considere o impacto do problema "
                    "e a urgência do atendimento."
                )

                observacao = st.text_area(
                    "Observações da triagem"
                )

                iniciar = st.form_submit_button(
                    "Assumir chamado e iniciar atendimento",
                    type="primary"
                )

            if iniciar:

                try:
                    resultado = realizar_triagem(
                        numero,
                        tecnico_id,
                        prioridade,
                        observacao
                    )

                    if resultado:
                        mensagem_sucesso(
                            f"Chamado {numero} atribuído a "
                            f"{tecnico['nome']}."
                        )
                    else:
                        st.warning(
                            "O chamado já pode ter sido triado."
                        )

                except (ValueError, PyMongoError) as erro:
                    st.error(str(erro))

    with aba2:

        meus = [
            c for c in listar_chamados()
            if c.get("tecnico_id") == tecnico["_id"]
        ]

        st.subheader("Chamados atribuídos ao técnico")

        tabela_chamados(meus)

        if meus:

            mapa_meus = {
                c["numero"]: c for c in meus
            }

            numero = st.selectbox(
                "Selecione um atendimento",
                list(mapa_meus.keys()),
                key="meu_atendimento",
                format_func=lambda n:
                    f"{n} - {mapa_meus[n]['titulo']}"
            )

            chamado = mapa_meus[numero]

            apresentar_chamado(chamado)

            if chamado["status"] in [
                "Em atendimento",
                "Aguardando"
            ]:

                with st.form(f"atendimento_{numero}"):

                    novo_status = st.selectbox(
                        "Atualizar status",
                        [
                            "Em atendimento",
                            "Aguardando",
                            "Resolvido"
                        ],
                        index=0 if chamado["status"]
                        == "Em atendimento" else 1
                    )

                    nova_prioridade = st.selectbox(
                        "Prioridade",
                        PRIORIDADES,
                        index=PRIORIDADES.index(
                            chamado["prioridade"]
                        )
                    )

                    observacao = st.text_area(
                        "Observações do atendimento"
                    )

                    solucao = st.text_area(
                        "Solução",
                        help="Obrigatória para resolver o chamado."
                    )

                    atualizar = st.form_submit_button(
                        "Registrar atualização",
                        type="primary"
                    )

                if atualizar:

                    try:
                        resultado = atualizar_status(
                            numero=numero,
                            tecnico_id=tecnico_id,
                            novo_status=novo_status,
                            observacao=observacao,
                            solucao=solucao if novo_status
                            == "Resolvido" else "",
                            nova_prioridade=nova_prioridade
                        )

                        if resultado:
                            mensagem_sucesso(
                                f"Chamado {numero} atualizado."
                            )
                        else:
                            st.warning(
                                "Não foi possível atualizar o chamado."
                            )

                    except (ValueError, PyMongoError) as erro:
                        st.error(str(erro))

            else:
                st.success("Este atendimento está encerrado.")

    with aba3:

        st.subheader("Consulta geral")

        c1, c2, c3 = st.columns(3)

        status = c1.selectbox(
            "Status",
            ["Todos"] + STATUS
        )

        categoria = c2.selectbox(
            "Categoria",
            ["Todas"] + CATEGORIAS
        )

        prioridade = c3.selectbox(
            "Prioridade",
            ["Todas", "Não definida"] + PRIORIDADES
        )

        registros = listar_chamados(
            status=None if status == "Todos" else status,
            categoria=None if categoria == "Todas" else categoria,
            prioridade=None if prioridade == "Todas" else prioridade
        )

        tabela_chamados(registros)


# PAINEL GERENCIAL

def painel_gerencial():

    st.header("📊 Painel gerencial")

    resumo = resumo_geral()

    c1, c2, c3 = st.columns(3)

    c1.metric("Total de chamados", resumo["total"])
    c2.metric("Abertos", resumo["abertos"])
    c3.metric("Em atendimento", resumo["em_atendimento"])

    c4, c5, c6 = st.columns(3)

    c4.metric("Aguardando", resumo["aguardando"])
    c5.metric("Resolvidos", resumo["resolvidos"])
    c6.metric("Técnicos ativos", resumo["tecnicos_ativos"])

    total = resumo["total"]

    percentual = (
        resumo["resolvidos"] / total
        if total else 0
    )

    st.markdown(
        f"**Percentual de chamados resolvidos: "
        f"{percentual * 100:.1f}%**"
    )

    st.progress(percentual)

    st.divider()

    esquerda, direita = st.columns(2)

    with esquerda:
        st.subheader("Chamados por status")
        grafico_barras(chamados_por_status())

    with direita:
        st.subheader("Chamados por prioridade")
        grafico_barras(chamados_por_prioridade())

    esquerda, direita = st.columns(2)

    with esquerda:
        st.subheader("Chamados por categoria")
        grafico_barras(chamados_por_categoria())

    with direita:
        st.subheader("Chamados por técnico")
        grafico_barras(
            chamados_por_tecnico(),
            campo="tecnico"
        )

    st.divider()

    st.subheader("Relatório geral de chamados")

    registros = listar_chamados()

    tabela_chamados(registros)

    dados_csv = [
        {
            "numero": c["numero"],
            "titulo": c["titulo"],
            "solicitante": c["solicitante"],
            "setor": c["setor"],
            "categoria": c["categoria"],
            "status": c["status"],
            "prioridade": c["prioridade"] or "Não definida",
            "tecnico": nome_tecnico(c.get("tecnico_id")),
            "data_abertura": formatar_data(c["data_abertura"]),
            "data_encerramento": formatar_data(
                c.get("data_encerramento")
            ),
            "solucao": c.get("solucao") or ""
        }
        for c in registros
    ]

    csv = pd.DataFrame(dados_csv).to_csv(
        index=False,
        sep=";"
    ).encode("utf-8-sig")

    st.download_button(
        "Exportar relatório CSV",
        data=csv,
        file_name="relatorio_helpdesk.csv",
        mime="text/csv"
    )

    st.caption(
        "Indicadores produzidos a partir de consultas "
        "e agregações executadas no MongoDB."
    )


# MENU PRINCIPAL

st.title("🎧 HelpDesk NoSQL")

st.caption(
    "Sistema de gerenciamento de chamados de suporte técnico"
)

st.sidebar.title("HelpDesk NoSQL")

pagina = st.sidebar.radio(
    "Menu principal",
    [
        "Portal do solicitante",
        "Portal do técnico",
        "Painel gerencial"
    ]
)

st.sidebar.divider()

try:
    testar_conexao()
    st.sidebar.success("MongoDB conectado")

except PyMongoError:
    st.sidebar.error("MongoDB desconectado")
    st.error("Não foi possível conectar ao banco de dados.")
    st.stop()

st.sidebar.caption("Banco de dados: helpdesk_nosql")

st.sidebar.markdown(
    "**Tecnologias utilizadas**\n\n"
    "Python · Streamlit · PyMongo · MongoDB · Pandas"
)

st.sidebar.divider()

st.sidebar.info(
    "Protótipo acadêmico. "
    "Seleção de perfis demonstrativa, sem autenticação."
)

st.sidebar.caption(
    "UNEMAT — Ciência da Computação\n\n"
    "Tópicos Especiais em Banco de Dados — 2026/2"
)

if "mensagem" in st.session_state:
    st.success(st.session_state.pop("mensagem"))

try:

    if pagina == "Portal do solicitante":
        portal_solicitante()

    elif pagina == "Portal do técnico":
        portal_tecnico()

    else:
        painel_gerencial()

except PyMongoError as erro:
    st.error(f"Erro de comunicação com o MongoDB: {erro}")
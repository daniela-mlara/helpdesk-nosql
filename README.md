# 🎧 HelpDesk NoSQL

Protótipo acadêmico de um sistema de gerenciamento de chamados de suporte técnico, desenvolvido individualmente no curso de Ciência da Computação da UNEMAT, na disciplina Tópicos Especiais em Banco de Dados (2026/2).

O projeto explora a aplicação de bancos de dados orientados a documentos ao atendimento de TI, desde a abertura da solicitação até o encerramento e a análise dos atendimentos.

## Funcionalidades

- **Portal do solicitante:** abertura, consulta, edição e exclusão de chamados antes da triagem.
- **Portal do técnico:** fila de triagem, atribuição de responsável, classificação de prioridade e atualização de status.
- **Atendimento:** registro de observações, histórico de alterações e solução obrigatória para encerramento.
- **Painel gerencial:** indicadores, gráficos por status, prioridade, categoria e técnico, filtros de consulta no portal técnico e exportação CSV.
- **Modelagem NoSQL:** campos específicos por categoria, documentos aninhados e referências entre chamados e técnicos.

## Tecnologias

Python · Streamlit · MongoDB · PyMongo · Pandas · Git/GitHub

## Arquitetura e organização

```text
Interface Streamlit (app.py)
  ├── chamados.py   — regras de negócio e operações CRUD
  ├── tecnicos.py   — cadastro e consulta de técnicos
  ├── relatorios.py — indicadores e pipelines de agregação
  └── database.py   — conexão e acesso às coleções MongoDB
```

O banco `helpdesk_nosql` utiliza as coleções `chamados` e `tecnicos`. O histórico e os detalhes específicos ficam incorporados aos documentos de chamados. A atribuição de técnicos utiliza referências `ObjectId`, e os relatórios utilizam operações como `$group`, `$match`, `$lookup` e `$project`.

## Executar localmente

Pré-requisitos: Python compatível com as dependências, MongoDB Community Server em execução local na porta 27017 e acesso ao terminal. Use uma instância isolada, exclusivamente com dados fictícios.

Exemplo para Windows PowerShell, dentro da pasta do projeto:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:MONGO_URI = "mongodb://localhost:27017/"
.\.venv\Scripts\python.exe setup_demo.py
.\.venv\Scripts\python.exe -m streamlit run app.py
```

O `setup_demo.py` cria os índices de unicidade para número de chamado e e-mail de técnico e insere um técnico fictício se ele ainda não existir. Não exclui registros. Caso já existam dados duplicados, a criação dos índices pode falhar; prefira uma instância de demonstração vazia.

A conexão utiliza a variável de ambiente `MONGO_URI`, com endereço local como padrão. Não publique credenciais ou dados reais.

## Testes

O projeto inclui um script de conexão (`teste_conexao.py`) e um script de testes funcionais com sete cenários e verificações por `assert` (`teste_chamados.py`). Consulte [TESTES.md](TESTES.md) para detalhes.

## Limitações e melhorias futuras

- Protótipo educacional: os perfis são selecionados na interface, sem autenticação nem autorização real. Não indicado para uso em produção ou com dados reais.
- Geração sequencial de chamados baseada no maior número existente; números podem ser reutilizados após a exclusão do maior registro. Um contador atômico seria uma melhoria.
- Tratamento de erros pode ser aprimorado para evitar exposição de detalhes técnicos.
- Evolução prevista: autenticação, autorização, testes automatizados isolados e melhorias de concorrência.

## Autoria

Daniela Menezes de Lara — graduanda em Ciência da Computação, UNEMAT.

Projeto acadêmico desenvolvido com apoio de ferramentas de inteligência artificial, pesquisa, estudo e validação prática.

[LinkedIn](https://www.linkedin.com/in/daniela-mlara/) · [GitHub](https://github.com/daniela-mlara)

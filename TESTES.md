# Testes — HelpDesk NoSQL

## Escopo

O arquivo `teste_chamados.py` contém sete cenários de integração com MongoDB, usando verificações `assert`. O arquivo `teste_conexao.py` verifica a comunicação com o servidor local e realiza consultas de diagnóstico.

| ID no script | Cenário | Resultado esperado |
|---|---|---|
| T11 | Cadastro de chamado | Chamado aberto, sem prioridade e sem técnico |
| T12 | Edição | Alteração persistida e histórico atualizado |
| T13 | Exclusão sem confirmação | Operação bloqueada |
| T14 | Exclusão com confirmação | Registro excluído |
| T15 | Triagem | Prioridade e técnico atribuídos; status Em atendimento |
| T16 | Encerramento sem solução | Operação bloqueada |
| T17 | Encerramento com solução | Status Resolvido, data de encerramento e histórico registrados |

## Execução

Somente em instância local isolada, com dados fictícios, após configurar as dependências e executar `setup_demo.py` conforme o README.

```powershell
.\.venv\Scripts\python.exe teste_conexao.py
.\.venv\Scripts\python.exe teste_chamados.py
```

O teste de conexão consulta o MongoDB local e pode informar que CH-0001 ainda não existe em uma base vazia; isso não significa falha de conexão.

O teste funcional cria, modifica e exclui chamados de teste e deixa um chamado resolvido no banco ao final. Depende do técnico fictício `carlos@example.com` estar ativo. Não execute em bases de produção.

## Registro de validação

Esta documentação descreve os cenários presentes no código. A execução dos testes não foi repetida durante a preparação desta versão de portfólio. Não representa auditoria de segurança, desempenho ou cobertura completa.

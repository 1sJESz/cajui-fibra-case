# KB Cajuí Fibra no Salesforce

Passo a passo do atendimento, dados do cliente, ajuda com IA e registro de melhorias.
Empresa fictícia, dados sintéticos. Desenvolvido por 1sJESz.

**Siga o guia com imagens: `guia_salesforce_kb_cajui.pdf`.** Aqui fica só o resumo.

## Instalar

No editor do Agentforce Vibes, com o zip já enviado, rode no terminal, uma linha por vez:

```
unzip -o kb_cajui_salesforce.zip
cd kb_cajui_salesforce
sf config set target-org SEU_USERNAME
sf project deploy start --source-dir force-app
sf org assign permset --name KB_Cajui
```

## O que tem dentro

| Parte | Para que serve |
|---|---|
| `kb_cajui_salesforce` | O aplicativo: tela, IA, melhorias, atendimentos e a base completa de clientes |
| `artigos_knowledge.zip` e `knowledge_campo` | Os 73 artigos para o Knowledge (opcional) |
| `base_de_conhecimento.xlsx` | Todos os processos em planilha, para revisar |

## De onde vêm os dados do cliente

A busca alcança a base inteira da Cajuí: **168.547 clientes**, sendo 148.245 ativos (inclui os suspensos) e 20.302 cancelados. São os mesmos do Sistema Cajuí e do banco de dados.

| Arquivo estático | O que guarda |
|---|---|
| `kbCajuiIndice` | Nome, código, telefone e CPF de todos, para a busca |
| `kbCajuiClientes1` a `7` | Cadastro, faturas, contatos, visitas e chip. Só abre a parte do cliente escolhido |
| `kbCajuiDados` | Os processos e 12 casos prontos para treinar |

**Por que arquivos, e não registros:** a conta gratuita guarda 5 MB de registros, mas aceita 250 MB de arquivos estáticos. A base compactada usa cerca de 28 MB. A consequência é que os clientes são só para consulta na KB: não aparecem em relatórios do Salesforce.

Em uma empresa real, esses dados viriam por integração com o sistema de cadastro, faturamento e rede do provedor.

## Protocolo e tabulação

O atendimento abre com protocolo. Para concluir, o operador marca tipo de contato, motivo e submotivo, tabulação e por onde enviou o protocolo. Tudo fica na aba **Atendimentos da KB**.

## Limites

- As consultas a sistema são simuladas.
- Todos os clientes são fictícios e estão na base da Cajuí (`cadastro_clientes.csv` e `faturas.csv`). O sinal da caixinha e a agenda dos técnicos não existem na base e são simulados. Prazos e regras internas são inventados.
- A tela passou em 11 testes automáticos, com todos os 425 caminhos.
- Para testar o código dentro da conta: `sf apex run test --class-names KbCajuiControllerTest --result-format human --wait 10`.

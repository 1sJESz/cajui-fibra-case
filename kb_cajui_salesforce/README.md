# KB Cajuí Fibra no Salesforce

Passo a passo do atendimento, dados do cliente, ajuda com IA e registro de melhorias.
Empresa fictícia, dados sintéticos. Desenvolvido por 1sJESz.

**Siga o guia com imagens: `guia_salesforce_kb_cajui.pdf`.** Aqui fica só o resumo.

## Instalar

No editor do Agentforce Vibes, com a pasta `kb_cajui_salesforce` já enviada, rode no terminal, uma linha por vez:

```
cd kb_cajui_salesforce
sf project deploy start --source-dir force-app
sf org assign permset --name KB_Cajui
```

## O que tem dentro

| Parte | Para que serve |
|---|---|
| `kb_cajui_salesforce` | O aplicativo: tela, IA, melhorias, atendimentos e clientes |
| `clientes_cajui.csv` | 1.000 clientes da base da Cajuí para importar na aba Clientes Cajuí |
| `artigos_knowledge.zip` e `knowledge_campo` | Os 73 artigos para o Knowledge (opcional) |
| `base_de_conhecimento.xlsx` | Todos os processos em planilha, para revisar |

## De onde vêm os dados do cliente

A tela lê a aba **Clientes Cajuí**. Se ela estiver vazia, usa os 12 casos que vêm no pacote.
Os 1.000 clientes são uma amostra dos 148.245 da base. A conta gratuita guarda 5 MB, cerca de 2.500 registros, por isso a base inteira fica no Sistema Cajuí e no banco de dados.
Na planilha, a coluna `Situação nos sistemas` diz o que cada sistema vai mostrar. Exemplo: `contrato=bloqueado; pag=nao|Nenhum pagamento da fatura FT0012138.` O texto depois da barra é o que aparece na tela.
Em uma empresa real, esses dados viriam do sistema de cadastro, faturamento e rede do provedor.

A coluna `Faturas e itens` traz todas as faturas do cliente, com cada item e a origem. É ela que abre em **Ver as faturas** e na investigação de cobrança.

## Protocolo e tabulação

O atendimento abre com protocolo. Para concluir, o operador marca tipo de contato, motivo e submotivo, tabulação e por onde enviou o protocolo. Tudo fica na aba **Atendimentos da KB**.

## Limites

- As consultas a sistema são simuladas.
- Todos os clientes são fictícios e estão na base da Cajuí (`cadastro_clientes.csv` e `faturas.csv`). O sinal da caixinha e a agenda dos técnicos não existem na base e são simulados. Prazos e regras internas são inventados.
- A tela passou em 10 testes e em 425 caminhos fora do Salesforce. A instalação em uma conta real e a resposta da IA ainda não foram testadas.
- Para testar o código dentro da conta: `sf apex run test --class-names KbCajuiControllerTest --result-format human --wait 10`.

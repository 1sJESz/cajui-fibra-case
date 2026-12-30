# Cajuí Fibra: a empresa do case

> **Empresa fictícia.** A Cajuí Fibra, as pessoas e todos os números deste projeto foram
> criados por código (`src/gerar_dados.py`, seed 42). Os sistemas citados em
> "Sistemas" são ferramentas reais do mercado, usadas aqui só para dar realismo ao cenário.

## Quem é

| | |
|---|---|
| **Nome** | Cajuí Fibra |
| **O que faz** | Provedor regional de internet por fibra óptica (FTTH) para residências |
| **Fundação** | 2015, em Aracati (CE) |
| **Slogan** | "Conectado com quem é daqui." |
| **Sede e central de atendimento** | Central de Relacionamento Aracati (atendimento próprio, não terceirizado) |
| **Cobertura** | Fortaleza, Aracati, Mossoró (RN), Russas, Limoeiro do Norte, Icapuí, Beberibe e Cascavel |
| **Clientes ativos** | 63.000 em jan/2026 → 74.429 em nov/2026 |
| **Receita recorrente (nov/2026)** | cerca de R$ 8,0 milhões por mês |

**A história:** a Cajuí nasceu como um pequeno provedor via rádio em Aracati e migrou toda a rede para fibra em 2018. Cresceu pelo litoral leste do Ceará e, em 2024, entrou em Mossoró (RN), hoje a segunda maior praça da empresa. Em 2026 acelerou as vendas, trocou o fornecedor de ONT, migrou o sistema de cobrança e passou a usar um assistente virtual no WhatsApp. Foi um ano de crescimento, e esse crescimento trouxe os problemas que este projeto investiga.

## Produtos

| Plano | Preço/mês | Clientes ativos (nov/26) |
|---|---|---|
| 400 Mega | R$ 89,90 | 22.294 |
| 600 Mega | R$ 99,90 | 27.101 |
| 800 Mega | R$ 119,90 | 14.746 |
| 1 Giga | R$ 149,90 | 10.288 |

Todos os planos incluem instalação grátis, roteador Wi-Fi em comodato e ONT. A empresa usa três modelos de ONT (fictícios): **Nexon N1** (base antiga), **Nexon N2** (padrão) e **Velox VX-200** (lote comprado em 2026).

## Como o cliente fala com a Cajuí

| Canal | Porta de entrada | O que resolve sozinho |
|---|---|---|
| **0800 (voz)** | URA | 2ª via da fatura e aviso de queda na região (massiva) |
| **WhatsApp** | Assistente virtual **Caju** | 2ª via, desbloqueio em confiança, troca de senha do Wi-Fi, reinício orientado |
| **App Cajuí** | Assistente virtual **Caju** | Mesmo do WhatsApp |

O que o autoatendimento não resolve vai para a fila humana da habilidade certa.

## Estrutura da operação

```
Gerência de CX
├── Coordenação de Atendimento ............ Hugo Rafael Barbosa Santos
│   ├── Suporte técnico (7 dias, 7h–23h) .. 3 supervisores, ~31 operadores (Manhã, Tarde, Noite)
│   ├── Financeiro (seg–sáb, 8h–20h) ...... 2 supervisores, ~15 operadores
│   └── Comercial e Retenção (seg–sáb) .... 2 supervisores, ~9 operadores
├── Coordenação de Qualidade .............. Rodrigo Rafael Oliveira Girão (gabarito da calibração)
│   └── 3 monitores de qualidade
├── NOC (Centro de Operações de Rede) ..... monitora a rede 24h e registra as quedas massivas
└── Campo ................................. 20 técnicos próprios + 12 da Fibra Rápida Serviços (terceirizada)
```

- **Escala:** 6x1, jornada de 6h20 com 40 min de pausa.
- **Monitoria:** 8 avaliações por operador por mês (5 aleatórias e 3 direcionadas), com checklist de 9 itens.
- **Calibração:** uma sessão por mês com 8 contatos. Cada monitor avalia duas vezes, com 15 dias de intervalo, e a coordenação dá o gabarito.

## Sistemas

| Uso | Ferramenta | Observação |
|---|---|---|
| **CRM + ERP de provedor** | **IXC Provedor** | Cadastro, contrato, financeiro, ordens de serviço e histórico de atendimento. É muito usado por provedores regionais no Brasil |
| Omnichannel e assistente virtual | **Blip** | WhatsApp e app; é onde roda o assistente Caju |
| Telefonia e URA | PABX IP (**Asterisk**) | 0800, URA e gravação das ligações |
| Monitoramento de rede (NOC) | **Zabbix** | Alarmes de OLT, energia e rompimento |
| Campo | App de OS do IXC | O técnico recebe a agenda e fecha a OS no celular |
| WFM e ponto | Excel + relógio de ponto | Escala 6x1 e controle de presença |
| Qualidade | Planilha de monitoria + **Power BI** | Checklist, calibração e painéis |
| Dados | **SQL** (banco de leitura do IXC) + **Python** | Extração e análise |

**Na prática, para o case:** cada tabela da pasta `data/` representa uma extração desses sistemas. `atendimentos` sai do IXC e do Blip, `ordens_servico` do IXC, `eventos_rede` do Zabbix/NOC, `ponto_diario` do WFM, e `monitorias` e `calibracao` da planilha de Qualidade.

## Metas da central

| Indicador | Meta |
|---|---|
| FCR (sem rechamada em 7 dias) | ≥ 85% |
| TMA | ≤ 600 s |
| CSAT | ≥ 4,0 |
| Nota de qualidade | ≥ 85 |
| Absenteísmo | ≤ 5% |
| Reparo dentro do SLA (48h) | ≥ 90% |
| Reincidência técnica em 30 dias | ≤ 10% |

## Linha do tempo de 2026

| Data | O que aconteceu |
|---|---|
| 15/02 | Início das instalações com a ONT Velox VX-200 (novo fornecedor) |
| 02/03 | Migração do sistema de cobrança; o envio da fatura por e-mail passa a falhar para parte da base |
| 13/04 | Ação corretiva: fatura também enviada por WhatsApp |
| 01/05 | Mossoró continua vendendo sem ampliar a capacidade da rede |
| 01/07 | Fim do uso da VX-200 em novas instalações |
| 04/08 | Confirmação da visita técnica por WhatsApp na véspera |

A tabela `marcos_operacao` traz esses mesmos marcos, para as análises de antes x depois.

## O seu papel no case

Em dezembro de 2026, a Cajuí contratou uma **Analista de Qualidade e CX** para entender por que a satisfação caiu e a rechamada subiu durante o ano, e para propor um plano de melhoria com metodologia (Pareto, Ishikawa, 5 Porquês, PDCA, DMAIC e estatística de nível Black Belt). Ela recebeu as extrações de janeiro a novembro, que são os dados deste projeto.

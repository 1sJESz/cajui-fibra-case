# Base de Conhecimento Oficial · Transferências, Escalonamentos & Retenção de Chamada (Cajuí Fibra & Cajuí Móvel)

> **Escopo:** Diretrizes oficiais de roteamento, transferência quente (assistida), retenção de alçada N1 e escalonamento entre setores da Cajuí Fibra & Cajuí Móvel (Genesys Cloud CX, Salesforce Service Cloud, Blip, IXC Provedor e Zabbix/NOC). Complementa `KB-051` (Passar para L2, Ouvidoria ou Supervisor).
> **Linguagem com o Cliente:** Nunca citar códigos internos (`KB-051`, `KB-TRF`, `L1/L2`, `NCG`) na fala com o cliente — explicar sempre em português natural e acolhedor.

---

## [KB-TRF-01] Matriz Oficial de Filas & Roteamento (Genesys Cloud CX)
- **Suporte Técnico L1 (`N1`):** sem sinal, luz vermelha/LOS, queda, lentidão, Wi-Fi, troca de senha, reinício ONT, abertura de OS dentro da regra.
- **Financeiro L1 (`N1`):** 2ª via, Pix/boleto, desbloqueio em confiança dentro da regra (`KB-022`: máx. 1 fatura até 30 dias, 1x/mês), dúvidas de vencimento e cobrança simples.
- **Comercial & Retenção L1 (`N1`):** contratação, upgrade/downgrade transparente (`kbCajuiPlanos`), Cajuí Móvel, pedidos de cancelamento e retenção.
- **Backoffice / Nível 2 (`L2` — Suporte, Financeiro ou Vendas/Retenção):** renegociação especial (`KB-023`), ajustes/estornos acima da alçada N1, defeitos recorrentes de rede/OLT/VX-200 sem resolução em L1.
- **Ouvidoria & Casos Críticos (`L3`):** Anatel, Procon, Reclame Aqui, consumidor.gov.br, suspeita de fraude na venda (`KB-054`), judicialização.
- **Regra de Cancelamento em Fila Técnica ou Financeira:**
  1. Se o cliente cair no Suporte Técnico dizendo *"quero cancelar"*, o operador **deve primeiro acolher e perguntar brevemente o motivo** — se for por falha técnica/instabilidade, verificar se consegue resolver ali mesmo.
  2. Se o cliente confirmar que deseja cancelar (por preço, mudança ou preferência), a transferência para **Retenção / Cancelamento** é **devida**, MAS deve seguir obrigatoriamente o rito de **Transferência Assistida (`KB-TRF-02`)** — nunca dizer *"vou transferir, tchau"* e desligar!

---

## [KB-TRF-02] Rito Obrigatório de Transferência Assistida (Quente)
1. **Acolhimento e Motivo:** confirmar a demanda do cliente e explicar com clareza **para qual equipe** ele será transferido e **por quê**.
2. **Protocolo e Identificação:** validar titularidade (quando aplicável) e informar o **número de protocolo** antes de transferir.
3. **Registro de Contexto no Salesforce (`KB-051`):** registrar no ticket o motivo do cliente, os testes já realizados, o resultado e o que falta resolver — impedindo que o cliente precise repetir toda a história.
4. **Manter o Cliente na Linha:** realizar a transferência no Genesys Cloud CX mantendo o cliente conectado até o encaminhamento efetivo.
   - **Erro Crítico (`NCG-01`):** despedir-se com *"tchau"* e encerrar a chamada em vez de transferir, ou transferir a frio derrubando a ligação.

---

## [KB-TRF-03] Prevenção à Transferência Indevida & Efeito Ping-Pong
- **Transferência Indevida (Empurrar Chamada):** transferir caso que está **100% dentro da alçada N1** do operador apenas para reduzir TMA ou evitar tratativa trabalhosa.
- **Transferência Cega (`KB-051`):** transferir para L2/Supervisor/outra fila sem realizar nem anotar os testes básicos obrigatórios.
- **Fila Incorreta (Ping-Pong):** enviar o cliente para um setor que não resolve a demanda (ex.: mandar pedido de cancelamento para Suporte Técnico ou mandar erro de fatura para Vendas).

---

## [KB-TRF-04] Falha de Áudio, Ruído, Headset & Ligação Muda na Chamada
- Quando houver **ruído intenso, chiado, falha no headset do operador, picotes ou áudio mudo**:
  1. Chamar o cliente **3 vezes** com pausas claras (*"Alô, [Nome], está me ouvindo?"*).
  2. Se o cliente responder que a ligação está muito ruim / sem áudio, confirmar que não há comunicação viável, informar que encerrará a chamada **por falta de comunicação** e avisar que serão realizadas **3 tentativas de retorno** (ou orientar retorno).
  3. **Classificação QA (Pilar Ferramenta):** quando o problema decorre de defeito no headset, ruído de telefonia/Genesys ou sinal ruim, a causa raiz pertence ao **Pilar Ferramenta** (ou **Cliente** se for sinal do aparelho dele) — **NÃO configurar `NCG-01` (Call Drop)** se o operador cumpriu o rito de falta de comunicação de boa-fé!

---

## [KB-TRF-05] Pilares de Responsabilidade em Transferências (5 Pilares)
- **Comportamento (Behavior):** transferência abrupta/fria, desligou dizendo "tchau", empurrou demanda resolúvel em N1, omitiu contexto no Salesforce.
- **Conhecimento (Knowledge):** transferiu para fila errada (ping-pong) ou desconhecia que tinha alçada N1 para resolver.
- **Processo & Regra de Negócio:** transferência obrigatória prevista na matriz de alçadas (ex.: cliente pediu cancelamento no Suporte e operador seguiu o rito completo para Retenção).
- **Ferramenta:** erro de roteamento na URA Genesys, queda técnica na transferência, indisponibilidade sistêmica ou falha de headset/áudio.
- **Cliente:** cliente escolheu a opção errada na URA ou trouxe uma segunda demanda de outro setor durante o contato.

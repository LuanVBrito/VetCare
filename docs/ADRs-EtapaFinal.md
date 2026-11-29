# VetCare — ADRs da Etapa Final

Registra o desvio novo em relação à arquitetura da Etapa 1 (`VetCare_Arquitetura_Documento`) e a situação dos ADRs
que ainda não foram aplicados. Os ADRs 001 a 006 (Etapa 1) e 007 a 009 (`ADRs-Etapa2.md`) continuam valendo.

| ADR | Título | Situação |
|---|---|---|
| ADR-010 | Pagamentos registrados sem integração com gateway externo | Novo (desvia da Seção 4.2 da Etapa 1) |

## Situação dos ADRs da Etapa 1 nesta entrega

| ADR | Aplicado? | Observação |
|---|---|---|
| ADR-001 Monólito modular em camadas | Sim | Cada requisito é um módulo com rotas, serviço e repositório. |
| ADR-002 RBAC com token | Sim | Ajustado pelo ADR-009. As informações clínicas e as financeiras têm perfis próprios (ver README). |
| ADR-003 Redundância e backup | Não | Diz respeito à implantação em produção; fica para quando o sistema for publicado. |
| ADR-004 Processamento assíncrono | Parcial | A fila de mensagens depende do REQ16 (notificações), que ficou fora desta entrega, e o cache da agenda não foi feito. A indexação foi aplicada (índices em `consultas`). |
| ADR-005 Módulos de domínio e adaptadores | Sim | Módulos isolados; o adaptador do gateway de pagamento não existe (ver ADR-010). |
| ADR-006 Banco relacional | Sim | SQLite no lugar de PostgreSQL, conforme o ADR-007. Integridade referencial e transações mantidas. |

---

## ADR-010: Pagamentos registrados sem integração com gateway externo

**Status:** Aceito (ajusta o Módulo de Pagamentos da Etapa 1)

**Contexto**

A Etapa 1 previu para o Módulo de Pagamentos a integração com um gateway de pagamento externo e um serviço de emissão
de recibo. O REQ14, porém, pede apenas o *registro* dos pagamentos relacionados às consultas e procedimentos
realizados. Integrar um gateway exige conta em um provedor, credenciais e ambiente de testes, o que está fora do
escopo desta entrega e dificultaria rodar o sistema a partir do repositório.

**Decisão**

O módulo de pagamentos apenas registra no banco o pagamento de uma consulta (descrição do que foi pago, valor e data).
Nenhuma chamada externa é feita, e a emissão de recibo, que não faz parte do REQ14, não foi implementada. O valor é
guardado em centavos (inteiro) para evitar erros de arredondamento nas somas do dashboard, e uma consulta cancelada
não pode receber pagamento.

**Consequências**

• Positiva: sem dependência de serviços de terceiros nem credenciais; o sistema roda com `python app.py`.
• Positiva: valores exatos nas somas do dashboard financeiro (REQ15).
• Negativa: o sistema não cobra o tutor nem concilia pagamentos automaticamente; o registro é feito manualmente
  pelo Administrador ou pelo Recepcionista.
• Mitigação: a integração poderá ser adicionada depois como um adaptador (Portas e Adaptadores, ADR-005) chamado pelo
  serviço de pagamentos, sem alterar as demais camadas.

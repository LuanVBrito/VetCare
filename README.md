# VetCare — Sistema de Gestão para Clínica Veterinária

Engenharia de Software 1 (UFBA) — Trabalho Final (evolução do Trabalho II).
Backend em **Python (Flask) + SQLite** e frontend em **HTML + JavaScript puro**.

## Requisitos implementados (14 de 17 ≈ 82%)

| Requisito | Descrição | Prioridade | Etapa |
|---|---|---|---|
| REQ01 | Manter Usuário (perfis: Administrador, Recepcionista, Veterinário) | Alta | 2 |
| REQ02 | Autenticar Usuário (login com token JWT) | Alta | 2 |
| REQ04 | Manter Tutor | Alta | 2 |
| REQ05 | Manter Animal (sempre associado a um tutor) | Alta | 2 |
| REQ06 | Manter Veterinário | Alta | 2 |
| REQ07 | Agendar Consulta (animal, tutor, veterinário, data e horário) | Alta | Final |
| REQ08 | Cancelar Consulta | Alta | Final |
| REQ09 | Consultar Agenda por dia, semana ou profissional | Alta | Final |
| REQ10 | Registrar Atendimento | Alta | Final |
| REQ11 | Manter Prontuário (histórico de atendimentos do animal) | Alta | Final |
| REQ12 | Registrar Vacinação | Média | Final |
| REQ13 | Emitir Prescrição | Média | Final |
| REQ14 | Registrar Pagamento | Alta | Final |
| REQ15 | Dashboard Financeiro | Média | Final |

### Fora desta entrega (ficam para uma próxima versão)

| Requisito | Descrição | Prioridade |
|---|---|---|
| REQ03 | Recuperar Senha | Média |
| REQ16 | Notificar Tutor | Média |
| REQ17 | Gerar Relatórios Gerenciais | Média |

## Como o sistema funciona

- **Agenda:** agenda e cancela consultas e filtra por dia, semana (segunda a domingo) e veterinário.
  A consulta nasce *Agendada*; vira *Cancelada* ao cancelar ou *Realizada* ao registrar o atendimento.
- **Atendimento:** é registrado a partir de uma consulta agendada (botão *Registrar atendimento* na agenda), com
  diagnóstico, procedimentos e observações. Cada consulta tem no máximo um atendimento.
- **Prontuário:** escolhendo o animal, mostra o histórico de atendimentos (mais recente primeiro) com as prescrições
  de cada um. As prescrições são adicionadas ali mesmo.
- **Vacinação:** registra vacina, data de aplicação e previsão da próxima dose (opcional).
- **Pagamentos:** registra o pagamento de uma consulta (descrição, valor e data). Consultas canceladas não recebem pagamento.
- **Dashboard:** total recebido e quantidade de atendimentos realizados em um período (por padrão, o mês atual).

## Perfis de acesso (RBAC)

| Perfil | Usuários | Tutores e animais | Veterinários | Agenda | Atendimento, prontuário, prescrição e vacinação | Pagamentos | Dashboard |
|---|---|---|---|---|---|---|---|
| Administrador | ler e alterar | ler e alterar | ler e alterar | agendar, cancelar e ver | registrar e ver | registrar e ver | ver |
| Recepcionista | sem acesso | ler e alterar | só ler | agendar, cancelar e ver | sem acesso | registrar e ver | sem acesso |
| Veterinário | sem acesso | só ler | só ler | só ver (registra atendimento) | registrar e ver | sem acesso | sem acesso |

As informações clínicas ficam restritas a Administrador e Veterinário, e as financeiras a Administrador e Recepcionista
(dashboard só para o Administrador). O servidor confere o perfil em toda requisição, e a tela esconde o que o perfil não pode usar.

## Como rodar

Pré-requisito: Python 3.10 ou superior.

```bash
git clone <URL-DO-REPOSITORIO>
cd vetcare
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python app.py
```

Abra **http://127.0.0.1:5000** no navegador.

Usuário inicial (criado automaticamente na primeira execução):

- e-mail: `admin@vetcare.com`
- senha: `admin123`

Use esse usuário para criar os demais (Recepcionista e Veterinário) na aba **Usuários**.
O banco é o arquivo `vetcare.db`, criado na primeira execução; para zerar os dados, apague o arquivo.
Se você já tinha um `vetcare.db` da versão anterior, as tabelas novas são criadas sozinhas e os dados são mantidos.

Variáveis de ambiente opcionais: `VETCARE_SECRET` (chave de assinatura do token — defina uma própria fora do
ambiente de desenvolvimento) e `VETCARE_ADMIN_SENHA` (senha do administrador inicial).

## Testes

```bash
python -m unittest discover -s tests -v
```

São 24 testes automatizados da API (`tests/test_api.py` e `tests/test_etapa_final.py`).

## Estrutura (monólito modular em camadas — ADR-001)

```
app.py                  ponto de entrada; registra os módulos
transversal/            db.py (SQLite), seguranca.py (JWT + RBAC), crud.py (base), validacao.py, erros.py
modulos/
  auth/                 login (REQ02)
  usuarios/             REQ01
  tutores/              REQ04
  animais/              REQ05
  veterinarios/         REQ06
  agendamento/          REQ07, REQ08, REQ09
  prontuario/           REQ10 (atendimento) e REQ11 (prontuário)
  prescricao/           REQ13
  vacinacao/            REQ12
  pagamentos/           REQ14
  dashboard/            REQ15
    rotas.py            camada de apresentação (HTTP)
    servico.py          regras de negócio e validações
    repositorio.py      acesso ao banco
frontend/               login.html, index.html, app.js, style.css
tests/                  testes automatizados da API
docs/                   ADRs-Etapa2.md (ADR-007 a 009) e ADRs-EtapaFinal.md (ADR-010)
```

## API (resumo)

Todas as rotas, exceto `POST /api/login`, exigem o cabeçalho `Authorization: Bearer <token>`.

| Método e rota | Função | Perfis |
|---|---|---|
| `POST /api/login` | corpo `{email, senha}`; devolve `{token, usuario}` | todos |
| `GET /api/me` | usuário autenticado | todos |
| `GET, POST /api/{usuarios,tutores,animais,veterinarios}` e `GET, PUT, DELETE /api/{recurso}/<id>` | cadastros (REQ01, 04, 05, 06) | ver tabela de perfis |
| `GET /api/consultas?data=AAAA-MM-DD&visao=dia\|semana&veterinario_id=N` | consultar agenda (REQ09) | todos |
| `POST /api/consultas` | agendar `{animal_id, veterinario_id, data, hora}` (REQ07) | Admin, Recepcionista |
| `POST /api/consultas/<id>/cancelar` | cancelar consulta (REQ08) | Admin, Recepcionista |
| `POST /api/atendimentos` | registrar `{consulta_id, diagnostico, procedimentos, observacoes}` (REQ10) | Admin, Veterinário |
| `GET /api/animais/<id>/prontuario` | histórico do animal com prescrições (REQ11) | Admin, Veterinário |
| `GET, POST /api/atendimentos/<id>/prescricoes` | listar e emitir `{medicamento, dosagem, instrucoes}` (REQ13) | Admin, Veterinário |
| `GET /api/vacinacoes?animal_id=N`, `POST /api/vacinacoes` | vacinação `{animal_id, tipo_vacina, data_aplicacao, proxima_dose}` (REQ12) | Admin, Veterinário |
| `GET, POST /api/pagamentos` | pagamentos `{consulta_id, descricao, valor, data_pagamento}` (REQ14) | Admin, Recepcionista |
| `GET /api/dashboard?inicio=AAAA-MM-DD&fim=AAAA-MM-DD` | total recebido e atendimentos no período (REQ15) | Admin |

Erros voltam como JSON `{"erro": "mensagem"}` com os códigos 400 (dados inválidos), 401 (não autenticado),
403 (sem permissão), 404 e 409 (duplicado, vínculo existente ou estado que não permite a operação, ex.: cancelar uma
consulta já realizada).

## Decisões arquiteturais

ADRs da Etapa 1: ADR-001 a ADR-006 (documento de arquitetura). ADRs das etapas seguintes:
[docs/ADRs-Etapa2.md](docs/ADRs-Etapa2.md) (SQLite no lugar de PostgreSQL, escolha da stack e Flask como ponto único
de entrada) e [docs/ADRs-EtapaFinal.md](docs/ADRs-EtapaFinal.md) (pagamentos sem gateway externo e situação dos ADRs adiados).

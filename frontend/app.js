// VetCare — frontend simples: um CRUD genérico configurado pela tabela ENTIDADES
// e duas telas montadas à mão (prontuário e dashboard).

const token = sessionStorage.getItem('token');
const usuario = JSON.parse(sessionStorage.getItem('usuario') || 'null');
if (!token || !usuario) location.href = '/login.html';

const PERFIS = ['ADMINISTRADOR', 'RECEPCIONISTA', 'VETERINARIO'];
const ADMIN = ['ADMINISTRADOR'];
const ADMIN_RECEP = ['ADMINISTRADOR', 'RECEPCIONISTA'];
const ADMIN_VET = ['ADMINISTRADOR', 'VETERINARIO'];
const TIPOS_CONSULTA = [
  ['Consulta',  'Consulta'],
  ['Retorno',  'Retorno'],
  ['Vacinação',  'Vacinação'],
  ['Cirurgia',  'Cirurgia'],
  ['Internação',  'Internação'],
  ['Castração',  'Castração'],
];

// ---------- formatação ----------
const pad = (n) => String(n).padStart(2, '0');
const hoje = () => { const d = new Date(); return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()); };
const fmtData = (v) => (v ? v.split('-').reverse().join('/') : '');
const fmtMoeda = (v) => 'R$ ' + Number(v).toFixed(2).replace('.', ',');
const fmtStatus = (v) => ({ AGENDADA: 'Agendada', CANCELADA: 'Cancelada', REALIZADA: 'Realizada' }[v] || v);
const rotuloAnimal = (a) => a.nome + ' — ' + a.tutor_nome;
const rotuloConsulta = (c) => fmtData(c.data) + ' ' + c.hora + ' — ' + c.animal_nome + ' (' + c.tutor_nome + ') — ' + c.veterinario_nome;

// Quem pode ver (leitura) e quem pode alterar (escrita) — o servidor também valida (RBAC).
// Campos: n = nome, l = rótulo, obrig = obrigatório, tipo, soLista / soNoForm = onde aparece,
// fonte = lista de outro recurso (select), coluna = campo mostrado na tabela, formato = formatação.
const ENTIDADES = {
  agenda: {
    titulo: 'Agenda', singular: 'consulta', caminho: 'consultas', rotuloNovo: 'Agendar consulta', tituloNovo: 'Agendar consulta',
    leitura: PERFIS, escrita: ADMIN_RECEP, editar: false, excluir: false,
    
    campos: [
      { n: 'data', l: 'Data', tipo: 'date', obrig: true, formato: fmtData },
      { n: 'hora', l: 'Hora', tipo: 'time', obrig: true },
      { n: 'tipo', l: 'Tipo', tipo: 'select', opcoes: TIPOS_CONSULTA, obrig: true, fixo: true },
      { n: 'animal_id', l: 'Animal', tipo: 'select', fonte: 'animais', rotuloOpcao: rotuloAnimal, obrig: true, coluna: 'animal_nome', fixo: true },
      { n: 'veterinario_id', l: 'Veterinário', tipo: 'select', fonte: 'veterinarios', obrig: true, coluna: 'veterinario_nome' },
      { n: 'status', l: 'Situação', soLista: true, formato: fmtStatus },
    ],
    filtros: [
      { n: 'data', l: 'Data', tipo: 'date' },
      { n: 'visao', l: 'Ver por', tipo: 'select', opcoes: [['dia', 'Dia'], ['semana', 'Semana']], semVazio: true },
      { n: 'veterinario_id', l: 'Veterinário', tipo: 'select', fonte: 'veterinarios', vazio: 'Todos' },
    ],
    acoes: [
      { rotulo: 'Editar', perfis: ADMIN_RECEP, visivel: (r) => r.status === 'AGENDADA', fazer: (r) => abrirForm('agenda', r) },
      { rotulo: 'Cancelar', perfis: ADMIN_RECEP, visivel: (r) => r.status === 'AGENDADA', fazer: cancelarConsulta },
      { rotulo: 'Registrar atendimento', perfis: ADMIN_VET, visivel: (r) => r.status === 'AGENDADA',
        fazer: (r) => abrirForm('atendimentos', null, { extra: { consulta_id: r.id } }) },
    ],
  },
  tutores: {
    titulo: 'Tutores', singular: 'tutor', leitura: PERFIS, escrita: ADMIN_RECEP,
    campos: [
      { n: 'nome', l: 'Nome', obrig: true },
      { n: 'cpf', l: 'CPF', obrig: true },
      { n: 'telefone', l: 'Telefone', obrig: true },
      { n: 'email', l: 'E-mail', tipo: 'email' },
      { n: 'endereco', l: 'Endereço' },
    ],
  },
  animais: {
    titulo: 'Animais', singular: 'animal', leitura: PERFIS, escrita: ADMIN_RECEP,
    campos: [
      { n: 'nome', l: 'Nome', obrig: true },
      { n: 'especie', l: 'Espécie', obrig: true, tipo: 'select', opcoes: [['Cão', 'Cão'], ['Gato', 'Gato'], ['Coelho', 'Coelho'], ['Hamster', 'Hamster'], ['Ave', 'Ave']] },
      { n: 'raca', l: 'Raça' },
      { n: 'sexo', l: 'Sexo', tipo: 'select', opcoes: [['M', 'Macho'], ['F', 'Fêmea']] },
      { n: 'data_nascimento', l: 'Nascimento', tipo: 'date', formato: fmtData },
      { n: 'tutor_id', l: 'Tutor', tipo: 'select', fonte: 'tutores', obrig: true, coluna: 'tutor_nome' },
    ],
  },
  veterinarios: {
    titulo: 'Veterinários', singular: 'veterinário', leitura: PERFIS, escrita: ADMIN,
    campos: [
      { n: 'nome', l: 'Nome', obrig: true },
      { n: 'crmv', l: 'CRMV', obrig: true },
      { n: 'especialidade', l: 'Especialidade', obrig: true, tipo: 'select', opcoes: [['Clínico geral', 'Clínico geral'], ['Dermatologia', 'Dermatologia'], ['Ortopedia', 'Ortopedia'], ['Cardiologia', 'Cardiologia'], ['Oftalmologia', 'Oftalmologia'], ['Cirurgia', 'Cirurgia'], ['Odontologia', 'Odontologia'], ['Felinos', 'Medicina de felinos'], ['Animais silvestres', 'Medicina de animais silvestres e não convencionais']] },
      { n: 'telefone', l: 'Telefone', obrig: true },
    ],
  },
  prontuario: { titulo: 'Prontuário', leitura: ADMIN_VET, tela: telaProntuario },
  vacinacao: {
    titulo: 'Vacinação', singular: 'vacinação', caminho: 'vacinacoes', rotuloNovo: 'Registrar vacinação', tituloNovo: 'Registrar vacinação',
    leitura: ADMIN_VET, escrita: ADMIN_VET, editar: false, excluir: false,
    campos: [
      { n: 'animal_id', l: 'Animal', tipo: 'select', fonte: 'animais', rotuloOpcao: rotuloAnimal, obrig: true, coluna: 'animal_nome' },
      { n: 'veterinario_id', l: 'Veterinário', tipo: 'select', fonte: 'veterinarios', rotuloOpcao: v => v.nome, obrig: true },
      { n: 'tipo_vacina', l: 'Vacina', obrig: true },
      { n: 'data_aplicacao', l: 'Aplicada em', tipo: 'date', obrig: true, formato: fmtData },
      { n: 'hora', l: 'Hora', tipo: 'time', obrig: true },
      { n: 'proxima_dose', l: 'Próxima dose', tipo: 'date', formato: fmtData },
    ],
    filtros: [{ n: 'animal_id', l: 'Animal', tipo: 'select', fonte: 'animais', rotuloOpcao: rotuloAnimal, vazio: 'Todos' }],
  },
  pagamentos: {
    titulo: 'Pagamentos', singular: 'pagamento', rotuloNovo: 'Registrar pagamento', tituloNovo: 'Registrar pagamento',
    leitura: ADMIN_RECEP, escrita: ADMIN_RECEP, editar: false, excluir: false,
    campos: [
      { n: 'consulta_id', l: 'Consulta', tipo: 'select', fonte: 'consultas', rotuloOpcao: rotuloConsulta,
        filtroOpcoes: (c) => c.status !== 'CANCELADA', obrig: true, soNoForm: true },
      { n: 'data_pagamento', l: 'Data', tipo: 'date', obrig: true, padrao: hoje, formato: fmtData },
      { n: 'animal_nome', l: 'Animal', soLista: true },
      { n: 'tutor_nome', l: 'Tutor', soLista: true },
      { n: 'descricao', l: 'Descrição (consulta, procedimento...)', obrig: true },
      { n: 'valor', l: 'Valor (R$)', tipo: 'number', obrig: true, formato: fmtMoeda },
    ],
  },
  dashboard: { titulo: 'Dashboard', leitura: ADMIN, tela: telaDashboard },
  usuarios: {
    titulo: 'Usuários', singular: 'usuário', leitura: ADMIN, escrita: ADMIN,
    campos: [
      { n: 'nome', l: 'Nome', obrig: true },
      { n: 'email', l: 'E-mail', tipo: 'email', obrig: true },
      { n: 'perfil', l: 'Perfil', tipo: 'select', obrig: true, opcoes: PERFIS.map((p) => [p, p]) },
      { n: 'senha', l: 'Senha (mín. 6)', tipo: 'password', soNoForm: true },
    ],
  },
  // formulários abertos a partir de outras telas (não aparecem no menu)
  atendimentos: {
    semMenu: true, singular: 'atendimento', tituloNovo: 'Registrar atendimento',
    campos: [
      { n: 'diagnostico', l: 'Diagnóstico', tipo: 'textarea', obrig: true },
      { n: 'procedimentos', l: 'Procedimentos realizados', tipo: 'textarea' },
      { n: 'observacoes', l: 'Observações', tipo: 'textarea' },
    ],
  },
  prescricoes: {
    semMenu: true, singular: 'prescrição', tituloNovo: 'Adicionar prescrição',
    campos: [
      { n: 'medicamento', l: 'Medicamento', obrig: true },
      { n: 'dosagem', l: 'Dosagem', obrig: true },
      { n: 'instrucoes', l: 'Instruções', tipo: 'textarea' },
    ],
  },
};

// ---------- utilidades ----------
function el(tag, props = {}, ...filhos) {
  const e = Object.assign(document.createElement(tag), props); // textContent evita XSS
  e.append(...filhos);
  return e;
}

function sair() {
  sessionStorage.clear();
  location.href = '/login.html';
}

async function api(caminho, opcoes = {}) {
  const r = await fetch('/api' + caminho, {
    ...opcoes,
    headers: { 'Content-Type': 'application/json', Authorization: 'Bearer ' + token },
  });
  if (r.status === 401) { sair(); throw new Error('Sessão expirada'); }
  const corpo = r.status === 204 ? null : await r.json();
  if (!r.ok) throw new Error((corpo && corpo.erro) || 'Erro inesperado');
  return corpo;
}

// Cria o controle de um campo (usado nos formulários e nos filtros).
async function criarControle(c, rotuloVazio) {
  if (c.tipo === 'select') {
    let opcoes = c.opcoes;
    if (c.fonte) {
      let itens = await api('/' + c.fonte);
      if (c.filtroOpcoes) itens = itens.filter(c.filtroOpcoes);
      const rotulo = c.rotuloOpcao || ((i) => i.nome);
      opcoes = itens.map((i) => [i.id, rotulo(i)]);
    }
    if (!c.semVazio) opcoes = [['', rotuloVazio], ...opcoes];
    return el('select', { name: c.n }, ...opcoes.map(([v, t]) => el('option', { value: v, textContent: t })));
  }
  if (c.tipo === 'textarea') return el('textarea', { name: c.n, rows: 3 });
  const entrada = el('input', { name: c.n, type: c.tipo || 'text' });
  if (c.tipo === 'number') { entrada.step = '0.01'; entrada.min = '0.01'; }
  return entrada;
}

// ---------- menu e telas ----------
let atual = null;
let recarregarAtual = () => {};

function montarMenu() {
  const menu = document.getElementById('menu');
  menu.replaceChildren();
  for (const [chave, ent] of Object.entries(ENTIDADES)) {
    if (ent.semMenu || !ent.leitura.includes(usuario.perfil)) continue;
    menu.append(el('button', { textContent: ent.titulo, id: 'menu-' + chave, onclick: () => mostrar(chave) }));
  }
}

async function mostrar(chave) {
  atual = chave;
  recarregarAtual = () => {};
  const ent = ENTIDADES[chave];
  document.querySelectorAll('nav button').forEach((b) => b.classList.toggle('ativo', b.id === 'menu-' + chave));
  const conteudo = document.getElementById('conteudo');
  const barra = el('div', { className: 'barra' }, el('h2', { textContent: ent.titulo }));
  conteudo.replaceChildren(barra);
  if (ent.tela) return ent.tela(conteudo);

  if (ent.escrita.includes(usuario.perfil)) {
    barra.append(el('button', { className: 'primario', textContent: ent.rotuloNovo || 'Novo', onclick: () => abrirForm(chave) }));
  }
  let filtros = null;
  if (ent.filtros) {
    filtros = await montarFiltros(ent.filtros, () => recarregarAtual());
    conteudo.append(filtros.barra);
  }
  const area = el('div');
  conteudo.append(area);

  recarregarAtual = async () => {
    try {
      const consulta = filtros ? filtros.consulta() : '';
      const registros = await api('/' + (ent.caminho || chave) + (consulta ? '?' + consulta : ''));
      area.replaceChildren(registros.length === 0
        ? el('div', { className: 'vazio', textContent: 'Nenhum registro encontrado.' })
        : montarTabela(chave, ent, registros));
    } catch (e) {
      area.replaceChildren(el('div', { className: 'erro', textContent: e.message }));
    }
  };
  await recarregarAtual();
}

async function montarFiltros(definicoes, aoMudar) {
  const controles = {};
  const barra = el('div', { className: 'filtros' });
  for (const f of definicoes) {
    const controle = await criarControle(f, f.vazio || 'Todos');
    controle.onchange = aoMudar;
    controles[f.n] = controle;
    barra.append(el('label', {}, f.l, controle));
  }
  const consulta = () => new URLSearchParams(
    Object.entries(controles).map(([n, c]) => [n, c.value]).filter(([, v]) => v)).toString();
  return { barra, consulta };
}

function montarTabela(chave, ent, registros) {
  const colunas = ent.campos.filter((c) => !c.soNoForm);
  const podeEscrever = ent.escrita.includes(usuario.perfil);
  const podeEditar = podeEscrever && ent.editar !== false;
  const podeExcluir = podeEscrever && ent.excluir !== false;
  const acoes = (ent.acoes || []).filter((a) => a.perfis.includes(usuario.perfil));

  const temAcoes = podeEditar || podeExcluir || acoes.length > 0;
  const cabecalho = el('tr', {}, ...colunas.map((c) => el('th', { textContent: c.l })));
  if (temAcoes) cabecalho.append(el('th', { textContent: 'Ações' }));
  const corpo = el('tbody');
  for (const reg of registros) {
    const linha = el('tr', {}, ...colunas.map((c) => {
      const valor = reg[c.coluna || c.n];
      return el('td', { textContent: c.formato ? c.formato(valor) : (valor ?? '') });
    }));
    const botoes = [];
    if (podeEditar) botoes.push(el('button', { textContent: 'Editar', onclick: () => abrirForm(chave, reg) }));
    if (podeExcluir) botoes.push(el('button', { textContent: 'Excluir', className: 'perigo', onclick: () => excluir(chave, reg) }));
    for (const a of acoes) {
      if (!a.visivel || a.visivel(reg)) botoes.push(el('button', { textContent: a.rotulo, onclick: () => a.fazer(reg) }));
    }
    if (temAcoes) linha.append(el('td', {}, ...botoes)); // mantém a coluna alinhada mesmo sem botões
    corpo.append(linha);
  }
  return el('table', {}, el('thead', {}, cabecalho), corpo);
}

async function excluir(chave, reg) {
  if (!confirm('Excluir "' + (reg.nome || reg.id) + '"?')) return;
  try {
    await api('/' + (ENTIDADES[chave].caminho || chave) + '/' + reg.id, { method: 'DELETE' });
    recarregarAtual();
  } catch (e) {
    alert(e.message);
  }
}

async function cancelarConsulta(reg) {
  if (!confirm('Cancelar a consulta de ' + reg.animal_nome + ' em ' + fmtData(reg.data) + ' às ' + reg.hora + '?')) return;
  try {
    await api('/consultas/' + reg.id + '/cancelar', { method: 'POST' });
    recarregarAtual();
  } catch (e) {
    alert(e.message);
  }
}

// ---------- prontuário (REQ11) ----------
async function telaProntuario(conteudo) {
  const animais = await api('/animais');
  const seletor = el('select', {}, el('option', { value: '', textContent: 'Selecione o animal...' }),
    ...animais.map((a) => el('option', { value: a.id, textContent: rotuloAnimal(a) })));
  const area = el('div');
  const carregar = async () => {
    area.replaceChildren();
    if (!seletor.value) return;
    try {
      const p = await api('/animais/' + seletor.value + '/prontuario');
      if (p.atendimentos.length === 0) {
        area.append(el('div', { className: 'vazio', textContent: 'Nenhum atendimento registrado para este animal.' }));
      }
      for (const a of p.atendimentos) area.append(cartaoAtendimento(a, carregar));
    } catch (e) {
      area.append(el('div', { className: 'erro', textContent: e.message }));
    }
  };
  seletor.onchange = carregar;
  conteudo.append(el('div', { className: 'filtros' }, el('label', {}, 'Animal', seletor)), area);
}

function cartaoAtendimento(a, recarregar) {
  const campo = (rotulo, texto) => (texto ? el('p', {}, el('b', { textContent: rotulo + ': ' }), texto) : '');
  const prescricoes = a.prescricoes.length
    ? el('ul', {}, ...a.prescricoes.map((p) => el('li', {
      textContent: p.medicamento + ' — ' + p.dosagem + (p.instrucoes ? ' — ' + p.instrucoes : '') })))
    : el('p', { className: 'discreto', textContent: 'Nenhuma prescrição.' });
  return el('div', { className: 'cartao' },
    el('h3', { textContent: fmtData(a.data) + ' às ' + a.hora + ' · ' + a.veterinario_nome }),
    campo('Diagnóstico', a.diagnostico), campo('Procedimentos', a.procedimentos), campo('Observações', a.observacoes),
    el('h4', { textContent: 'Prescrições' }), prescricoes,
    el('button', {
      textContent: 'Adicionar prescrição',
      onclick: () => abrirForm('prescricoes', null, { caminho: '/atendimentos/' + a.id + '/prescricoes', aoSalvar: recarregar }),
    }));
}

// ---------- dashboard financeiro (REQ15) ----------
async function telaDashboard(conteudo) {
  const inicio = el('input', { type: 'date', value: hoje().slice(0, 8) + '01' });
  const fim = el('input', { type: 'date', value: hoje() });
  const cartoes = el('div', { className: 'cartoes' });
  const numero = (rotulo, valor) => el('div', { className: 'cartao-num' },
    el('p', { className: 'rotulo', textContent: rotulo }), el('p', { className: 'valor', textContent: valor }));
  const atualizar = async () => {
    cartoes.replaceChildren();
    try {
      const r = await api('/dashboard?inicio=' + inicio.value + '&fim=' + fim.value);
      cartoes.append(numero('Total recebido', fmtMoeda(r.total_recebido)),
        numero('Atendimentos realizados', String(r.quantidade_atendimentos)));
    } catch (e) {
      cartoes.append(el('div', { className: 'erro', textContent: e.message }));
    }
  };
  inicio.onchange = atualizar;
  fim.onchange = atualizar;
  conteudo.append(el('div', { className: 'filtros' }, el('label', {}, 'De', inicio), el('label', {}, 'Até', fim)), cartoes);
  await atualizar();
}

// ---------- formulário (criar / editar) ----------
const dialogo = document.getElementById('dialogo');
const form = document.getElementById('form');
let estado = null;

// opcoes: extra (campos fixos enviados junto), caminho (rota de envio) e aoSalvar (o que fazer depois)
async function abrirForm(chave, reg = null, opcoes = {}) {
  const ent = ENTIDADES[chave];
  estado = { chave, reg, extra: opcoes.extra, caminho: opcoes.caminho, aoSalvar: opcoes.aoSalvar || (() => recarregarAtual()) };
  document.getElementById('titulo-form').textContent = reg ? 'Editar ' + ent.singular : (ent.tituloNovo || 'Novo(a) ' + ent.singular);
  document.getElementById('erro-form').textContent = '';
  const campos = document.getElementById('campos');
  campos.replaceChildren();

  for (const c of ent.campos.filter((x) => !x.soLista && (!reg || !x.soNovo))) {
    const entrada = await criarControle(c, c.obrig ? 'Selecione...' : '—');
    entrada.required = c.n === 'senha' ? !reg : !!c.obrig; // senha só é obrigatória ao criar
    entrada.disabled = !!(reg && c.fixo);
    if (reg && c.n !== 'senha') entrada.value = reg[c.n] ?? '';
    else if (c.padrao) entrada.value = c.padrao();
    campos.append(el('label', {}, c.l + (c.obrig ? ' *' : ''), entrada));
  }
  dialogo.showModal();
}

document.getElementById('cancelar').onclick = () => dialogo.close();

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  const ent = ENTIDADES[estado.chave];
  const dados = Object.fromEntries(new FormData(form));
  for (const c of ent.campos) if (c.fonte && dados[c.n]) dados[c.n] = Number(dados[c.n]);
  if (estado.reg && !dados.senha) delete dados.senha; // senha vazia na edição = manter a atual
  Object.assign(dados, estado.extra || {});
  try {
    const base = estado.caminho || '/' + (ent.caminho || estado.chave);
    await api(estado.reg ? base + '/' + estado.reg.id : base, { method: estado.reg ? 'PUT' : 'POST', body: JSON.stringify(dados) });
    dialogo.close();
    await estado.aoSalvar();
  } catch (err) {
    document.getElementById('erro-form').textContent = err.message;
  }
});

// ---------- início ----------
document.getElementById('quem').textContent = usuario.nome + ' (' + usuario.perfil + ')';
document.getElementById('sair').onclick = sair;
montarMenu();
mostrar(Object.keys(ENTIDADES).find((k) => !ENTIDADES[k].semMenu && ENTIDADES[k].leitura.includes(usuario.perfil)));

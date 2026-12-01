
(() => {
  const VERDE = '#1F6F5C';

  const STATUS = [
    { chave: 'REALIZADA', rotulo: 'Realizadas', cor: '#12906B' },
    { chave: 'AGENDADA', rotulo: 'Agendadas', cor: '#E8A33D' },
    { chave: 'CANCELADA', rotulo: 'Canceladas', cor: '#C0504D' },
  ];

  const CSS = `
  .dash { position: relative; transition: opacity .15s; }
  .dash.carregando { opacity: .55; }
  .dash h3 { margin: 0 0 12px; font-size: 16px; }
  .dash .sub { color: #666; font-size: 13px; margin: -8px 0 12px; }
  .dash-filtros { display: flex; flex-wrap: wrap; gap: 12px 20px; align-items: flex-end; margin-bottom: 16px; }
  .dash-chips, .dash-seg { display: inline-flex; flex-wrap: wrap; gap: 6px; }
  .dash-chips button, .dash-seg button { border: 1px solid #cfd6dc; background: #fff; color: #333; border-radius: 999px;
    padding: 6px 14px; font-size: 14px; cursor: pointer; }
  .dash-chips button:hover, .dash-seg button:hover { background: #eef3f1; }
  .dash-chips button[aria-pressed=true], .dash-seg button[aria-pressed=true] { background: ${VERDE}; border-color: ${VERDE}; color: #fff; }
  .dash-seg button { padding: 4px 12px; font-size: 13px; }
  .dash-datas { display: flex; gap: 12px; }
  .dash-datas label { display: flex; flex-direction: column; gap: 4px; font-size: 13px; margin: 0; }
  .dash-datas input { min-width: 150px; width: auto; }
  .dash-kpis { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 16px; margin-bottom: 16px; }
  .dash-kpi { background: #fff; border-radius: 8px; padding: 16px 20px; }
  .dash-kpi .rotulo { margin: 0; color: #555; font-size: 14px; }
  .dash-kpi .valor { margin: 4px 0 6px; font-size: 30px; font-weight: 700; color: ${VERDE}; }
  .dash-kpi .variacao { margin: 0; font-size: 13px; color: #555; }
  .dash-kpi .seta { font-weight: 700; margin-right: 4px; }
  .dash-kpi .seta.bom { color: #12906B; } .dash-kpi .seta.ruim { color: #C0504D; } .dash-kpi .seta.neutro { color: #888; }
  .dash-grade { display: grid; grid-template-columns: 1fr; gap: 16px; margin-bottom: 16px; }
  @media (min-width: 1000px) { .dash-grade.dois { grid-template-columns: 1fr 1fr; } }
  .dash-card { background: #fff; border-radius: 8px; padding: 16px 20px; min-width: 0; }
  .dash-card .cab { display: flex; justify-content: space-between; align-items: center; gap: 8px; flex-wrap: wrap; margin-bottom: 8px; }
  .dash-card .cab h3 { margin: 0; }
  .dash svg { display: block; width: 100%; height: auto; }
  .dash svg text { font-family: inherit; fill: #666; font-size: 11px; }
  .dash svg .grade { stroke: #e6e9ec; stroke-width: 1; }
  .dash svg .barra { fill: ${VERDE}; transition: opacity .1s; }
  .dash svg .barra.dest { opacity: .78; }
  .dash svg .faixa { fill: ${VERDE}; opacity: 0; }
  .dash svg .faixa.sel { opacity: .1; }
  .dash svg .alvo { fill: transparent; cursor: pointer; outline: none; }
  .dash svg .alvo:focus-visible { stroke: ${VERDE}; stroke-width: 2; }
  .dash svg .valor-pico { fill: #222; font-weight: 600; }
  .dash svg .fatia { transition: opacity .1s, transform .1s; cursor: default; }
  .dash svg .fatia.apagada { opacity: .35; }
  .dash svg .centro-num { fill: #222; font-size: 26px; font-weight: 700; }
  .dash svg .centro-txt { font-size: 12px; }
  .dash-detalhe { margin: 8px 0 0; padding: 8px 12px; background: #eef3f1; border-radius: 6px; font-size: 14px; color: #333; min-height: 20px; }
  .dash-rosca { display: flex; align-items: center; gap: 24px; flex-wrap: wrap; }
  .dash-rosca svg { width: 200px; flex: none; }
  .dash-legenda { display: flex; flex-direction: column; gap: 6px; }
  .dash-legenda button { display: flex; align-items: center; gap: 8px; border: 1px solid transparent; background: none; border-radius: 6px;
    padding: 6px 10px; font-size: 14px; color: #222; cursor: pointer; text-align: left; }
  .dash-legenda button:hover { background: #f1f3f5; }
  .dash-legenda button[aria-pressed=false] { color: #888; text-decoration: line-through; }
  .dash-legenda .cor { width: 12px; height: 12px; border-radius: 3px; flex: none; }
  .dash-legenda button[aria-pressed=false] .cor { opacity: .35; }
  .dash-legenda b { margin-left: auto; padding-left: 12px; }
  .dash-vets { display: flex; flex-direction: column; gap: 8px; }
  .dash-vet { display: grid; grid-template-columns: 130px 1fr; gap: 10px; align-items: center; padding: 3px 4px; border-radius: 6px; font-size: 14px; }
  .dash-vet:hover { background: #f1f3f5; }
  .dash-vet .nome { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; color: #222; }
  .dash-vet .area { display: flex; align-items: center; gap: 8px; }
  .dash-vet .fio { height: 16px; background: ${VERDE}; border-radius: 0 4px 4px 0; min-width: 2px; transition: width .25s; }
  .dash-vet .num { font-weight: 600; color: #222; white-space: nowrap; }
  .dash-vazio { color: #777; padding: 24px 0; text-align: center; }
  .dash-tip { position: absolute; z-index: 5; pointer-events: none; background: #fff; border: 1px solid #cfd6dc; border-radius: 6px;
    box-shadow: 0 4px 14px rgba(0,0,0,.12); padding: 8px 10px; font-size: 13px; color: #555; white-space: nowrap; display: none; }
  .dash-tip .t { color: #666; margin-bottom: 4px; }
  .dash-tip .l { display: flex; gap: 10px; justify-content: space-between; }
  .dash-tip .l b { color: #111; font-size: 14px; }
  .dash details { margin-top: 10px; font-size: 14px; }
  .dash summary { cursor: pointer; color: #555; }
  .dash table { border-collapse: collapse; width: 100%; margin-top: 8px; }
  .dash th, .dash td { text-align: left; padding: 4px 8px; border-bottom: 1px solid #eceff1; }
  .dash td.n, .dash th.n { text-align: right; }
  .dash .tabela-rolavel { max-height: 260px; overflow: auto; }
  `;

  const pad = (n) => String(n).padStart(2, '0');
  const iso = (d) => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
  const deIso = (s) => { const [a, m, d] = s.split('-').map(Number); return new Date(a, m - 1, d || 1); };
  const somarDias = (d, n) => new Date(d.getFullYear(), d.getMonth(), d.getDate() + n);
  const brl = (v) => Number(v).toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' }).replace(/\u00a0/g, ' ');
  const brlCurto = (v) => 'R$ ' + (v >= 10000 ? Math.round(v / 1000) + ' mil' : String(Math.round(v * 100) / 100).replace('.', ','));
  const inteiro = (v) => String(Math.round(v));

  const h = (tag, props = {}, ...filhos) => {
    const e = Object.assign(document.createElement(tag), props); 
    e.append(...filhos);
    return e;
  };
  const s = (tag, attrs = {}, ...filhos) => {
    const e = document.createElementNS('http://www.w3.org/2000/svg', tag);
    for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
    e.append(...filhos);
    return e;
  };

  const MESES = ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez'];

  const PRESETS = [
    ['Hoje', (t) => [t, t]],
    ['7 dias', (t) => [somarDias(t, -6), t]],
    ['30 dias', (t) => [somarDias(t, -29), t]],
    ['Este mês', (t) => [new Date(t.getFullYear(), t.getMonth(), 1), t]],
    ['Mês passado', (t) => [new Date(t.getFullYear(), t.getMonth() - 1, 1), new Date(t.getFullYear(), t.getMonth(), 0)]],
    ['Este ano', (t) => [new Date(t.getFullYear(), 0, 1), t]],
  ];

  function rotuloPonto(chave, agrup, longo) {
    const d = deIso(chave);
    if (agrup === 'mes') {
      return longo ? d.toLocaleDateString('pt-BR', { month: 'long', year: 'numeric' })
        : `${MESES[d.getMonth()]}/${String(d.getFullYear()).slice(2)}`;
    }
    return longo ? d.toLocaleDateString('pt-BR', { weekday: 'short', day: '2-digit', month: '2-digit', year: 'numeric' })
      : `${pad(d.getDate())}/${pad(d.getMonth() + 1)}`;
  }

  function escalaY(max, inteiros) {
    if (max <= 0) return { topo: inteiros ? 4 : 100, passo: inteiros ? 1 : 25 };
    const bruto = max / 4;
    const pot = Math.pow(10, Math.floor(Math.log10(bruto)));
    let passo = [1, 2, 2.5, 5, 10].map((m) => m * pot).find((p) => p >= bruto);
    if (inteiros) passo = Math.max(1, Math.ceil(passo));
    return { topo: passo * 4, passo };
  }

  function variacao(atual, anterior, { pontos = false, menorMelhor = false } = {}) {
    let seta = '–', classe = 'neutro', texto;
    if (anterior === null) texto = 'sem dados no período anterior';
    else if (atual === anterior) texto = 'igual ao período anterior';
    else if (!pontos && anterior === 0) { seta = '▲'; classe = menorMelhor ? 'ruim' : 'bom'; texto = 'sem movimento no período anterior'; }
    else {
      const dif = pontos ? atual - anterior : ((atual - anterior) / anterior) * 100;
      const sobe = dif > 0;
      seta = sobe ? '▲' : '▼';
      classe = (sobe !== menorMelhor) ? 'bom' : 'ruim';
      texto = `${Math.abs(dif).toFixed(1).replace('.', ',')}${pontos ? ' p.p.' : '%'} vs período anterior`;
    }
    return { seta, classe, texto };
  }


  window.montarDashboard = async function montarDashboard(conteudo) {
    if (!document.getElementById('dash-css')) document.head.append(h('style', { id: 'dash-css', textContent: CSS }));

    const raiz = h('div', { className: 'dash' });
    const dica = h('div', { className: 'dash-tip' });
    raiz.append(dica);

    const estado = { preset: '30 dias', metrica: 'recebido', metricaVet: 'recebido', sel: null, ocultos: new Set(), dados: null, resumo: null };
    let pedido = 0;

   
    function mostrarDica(titulo, linhas, x, y) {
      dica.replaceChildren(h('div', { className: 't', textContent: titulo }),
        ...linhas.map(([rot, val]) => h('div', { className: 'l' }, h('span', { textContent: rot }), h('b', { textContent: val }))));
      dica.style.display = 'block';
      const r = raiz.getBoundingClientRect();
      let px = x - r.left + 14;
      const py = y - r.top + 14;
      if (px + dica.offsetWidth > r.width) px = x - r.left - dica.offsetWidth - 14;
      dica.style.left = Math.max(0, px) + 'px';
      dica.style.top = py + 'px';
    }
    const esconderDica = () => { dica.style.display = 'none'; };


    const inicio = h('input', { type: 'date' });
    const fim = h('input', { type: 'date' });
    const chips = h('div', { className: 'dash-chips', role: 'group', ariaLabel: 'Período' });
    const botoesChip = PRESETS.map(([nome]) => {
      const b = h('button', { type: 'button', textContent: nome, onclick: () => aplicarPreset(nome) });
      chips.append(b);
      return [nome, b];
    });
    const marcarChips = () => botoesChip.forEach(([nome, b]) => b.setAttribute('aria-pressed', String(nome === estado.preset)));

    function aplicarPreset(nome) {
      const [a, b] = PRESETS.find(([n]) => n === nome)[1](new Date());
      estado.preset = nome;
      inicio.value = iso(a);
      fim.value = iso(b);
      carregar();
    }
    const aoMudarData = () => {
      if (!inicio.value || !fim.value) return;
      estado.preset = null;
      carregar();
    };
    inicio.onchange = aoMudarData;
    fim.onchange = aoMudarData;

    const filtros = h('div', { className: 'dash-filtros' }, chips,
      h('div', { className: 'dash-datas' }, h('label', {}, 'De', inicio), h('label', {}, 'Até', fim)));

    const kpis = h('div', { className: 'dash-kpis' });
    const cardSerie = h('section', { className: 'dash-card' });
    const rosca = h('section', { className: 'dash-card' });
    const vets = h('section', { className: 'dash-card' });
    const erro = h('div', { className: 'erro' });
    raiz.append(filtros, erro, kpis, h('div', { className: 'dash-grade' }, cardSerie),
      h('div', { className: 'dash-grade dois' }, rosca, vets));
    conteudo.append(raiz);

    function segmentado(opcoes, ativa, aoEscolher, rotulo) {
      const seg = h('div', { className: 'dash-seg', role: 'group', ariaLabel: rotulo });
      for (const [valor, texto] of opcoes) {
        seg.append(h('button', { type: 'button', textContent: texto, onclick: () => aoEscolher(valor) }));
        seg.lastChild.setAttribute('aria-pressed', String(valor === ativa));
      }
      return seg;
    }


    function desenharKpis() {
      const { resumo, dados } = estado;
      const t = dados.totais;
      const a = dados.anterior;
      const recebido = resumo.total_recebido ?? t.recebido;
      const atend = resumo.quantidade_atendimentos ?? t.atendimentos;
      const ticket = atend > 0 ? recebido / atend : null;
      const ticketAnt = a.atendimentos > 0 ? a.recebido / a.atendimentos : null;
      const taxa = t.consultas > 0 ? (t.canceladas / t.consultas) * 100 : null;
      const taxaAnt = a.consultas > 0 ? (a.canceladas / a.consultas) * 100 : null;
      const semAnt = (x) => (a.recebido === 0 && a.atendimentos === 0 && a.consultas === 0 ? null : x);

      const cartao = (rotulo, valor, v, titulo) => h('div', { className: 'dash-kpi', title: titulo },
        h('p', { className: 'rotulo', textContent: rotulo }),
        h('p', { className: 'valor', textContent: valor }),
        h('p', { className: 'variacao' }, h('span', { className: 'seta ' + v.classe, textContent: v.seta }), v.texto));

      kpis.replaceChildren(
        cartao('Total recebido', brl(recebido), variacao(recebido, semAnt(a.recebido)), 'Período anterior: ' + brl(a.recebido)),
        cartao('Atendimentos realizados', inteiro(atend), variacao(atend, semAnt(a.atendimentos)), 'Período anterior: ' + a.atendimentos),
        cartao('Valor médio por atendimento', ticket === null ? '—' : brl(ticket),
          ticket === null ? variacao(0, null) : variacao(ticket, ticketAnt), 'Total recebido ÷ atendimentos'),
        cartao('Taxa de cancelamento', taxa === null ? '—' : taxa.toFixed(1).replace('.', ',') + '%',
          taxa === null ? variacao(0, null) : variacao(taxa, taxaAnt, { pontos: true, menorMelhor: true }),
          t.canceladas + ' canceladas em ' + t.consultas + ' consultas'));
    }


    function desenharSerie() {
      const { serie } = estado.dados;
      const pts = serie.pontos;
      const m = estado.metrica;
      const dinheiro = m === 'recebido';
      const fmt = dinheiro ? brl : inteiro;
      const fmtEixo = dinheiro ? brlCurto : inteiro;
      const W = 720, H = 260, ML = 64, MR = 12, MT = 20, MB = 28;
      const larg = W - ML - MR, alt = H - MT - MB;
      const max = Math.max(0, ...pts.map((p) => p[m]));
      const { topo, passo } = escalaY(max, !dinheiro);
      const y = (v) => MT + alt - (v / topo) * alt;
      const passoX = larg / pts.length;
      const larguraBarra = Math.min(24, Math.max(2, passoX - 4));
      const svg = s('svg', { viewBox: `0 0 ${W} ${H}`, role: 'img',
        'aria-label': `${dinheiro ? 'Receita' : 'Atendimentos'} por ${serie.agrupamento === 'mes' ? 'mês' : 'dia'}` });

      for (let v = 0; v <= topo + 1e-9; v += passo) {
        svg.append(s('line', { class: 'grade', x1: ML, x2: W - MR, y1: y(v), y2: y(v) }),
          s('text', { x: ML - 8, y: y(v) + 4, 'text-anchor': 'end' }, fmtEixo(v)));
      }
      const cada = Math.ceil(pts.length / 8);
      const picoIdx = max > 0 ? pts.findIndex((p) => p[m] === max) : -1;
      const detalhe = h('p', { className: 'dash-detalhe' });
      const mostrarDetalhe = () => {
        const p = pts[estado.sel];
        detalhe.textContent = p
          ? `${rotuloPonto(p.chave, serie.agrupamento, true)}: ${brl(p.recebido)} recebidos · ${p.atendimentos} atendimento(s)`
          : 'Clique em uma coluna para fixar os detalhes aqui.';
      };

      const faixas = [], barras = [];
      pts.forEach((p, i) => {
        const cx = ML + i * passoX + passoX / 2;
        const x0 = cx - larguraBarra / 2;
        const v = p[m];
        const topoBarra = v > 0 ? Math.min(y(v), MT + alt - 2) : MT + alt;
        const r = Math.min(4, larguraBarra / 2, MT + alt - topoBarra);
        const faixa = s('rect', { class: 'faixa' + (estado.sel === i ? ' sel' : ''), x: ML + i * passoX, y: MT, width: passoX, height: alt });
        faixas.push(faixa);
        svg.append(faixa);
        if (v > 0) {
          const base = MT + alt;
          const barra = s('path', { class: 'barra',
            d: `M${x0},${base} V${topoBarra + r} Q${x0},${topoBarra} ${x0 + r},${topoBarra} H${x0 + larguraBarra - r} Q${x0 + larguraBarra},${topoBarra} ${x0 + larguraBarra},${topoBarra + r} V${base} Z` });
          barras[i] = barra;
          svg.append(barra);
        }
        if (i % cada === 0) svg.append(s('text', { x: cx, y: H - 8, 'text-anchor': 'middle' }, rotuloPonto(p.chave, serie.agrupamento, false)));
        if (i === picoIdx) svg.append(s('text', { class: 'valor-pico', x: cx, y: topoBarra - 5, 'text-anchor': 'middle' }, fmtEixo(v)));
      });


      pts.forEach((p, i) => {
        const alvo = s('rect', { class: 'alvo', x: ML + i * passoX, y: MT, width: passoX, height: alt, tabindex: 0, role: 'button',
          'aria-label': `${rotuloPonto(p.chave, serie.agrupamento, true)}: ${brl(p.recebido)}, ${p.atendimentos} atendimentos` });
        const linhas = () => (dinheiro
          ? [['Recebido', brl(p.recebido)], ['Atendimentos', String(p.atendimentos)]]
          : [['Atendimentos', String(p.atendimentos)], ['Recebido', brl(p.recebido)]]);
        const entrar = (ev, foco) => {
          if (barras[i]) barras[i].classList.add('dest');
          const caixa = alvo.getBoundingClientRect();
          mostrarDica(rotuloPonto(p.chave, serie.agrupamento, true), linhas(),
            foco ? caixa.left + caixa.width / 2 : ev.clientX, foco ? caixa.top + 10 : ev.clientY);
        };
        alvo.addEventListener('pointermove', (ev) => entrar(ev, false));
        alvo.addEventListener('focus', (ev) => entrar(ev, true));
        const sair = () => { if (barras[i]) barras[i].classList.remove('dest'); esconderDica(); };
        alvo.addEventListener('pointerleave', sair);
        alvo.addEventListener('blur', sair);
        const escolher = () => {
          estado.sel = estado.sel === i ? null : i;
          faixas.forEach((f, k) => f.classList.toggle('sel', k === estado.sel));
          mostrarDetalhe();
        };
        alvo.addEventListener('click', escolher);
        alvo.addEventListener('keydown', (ev) => { if (ev.key === 'Enter' || ev.key === ' ') { ev.preventDefault(); escolher(); } });
        svg.append(alvo);
      });

      const titulo = serie.agrupamento === 'mes' ? 'por mês' : 'por dia';
      const tabela = h('table', {}, h('thead', {}, h('tr', {}, h('th', { textContent: serie.agrupamento === 'mes' ? 'Mês' : 'Dia' }),
        h('th', { className: 'n', textContent: 'Recebido' }), h('th', { className: 'n', textContent: 'Atendimentos' }))),
      h('tbody', {}, ...pts.map((p) => h('tr', {}, h('td', { textContent: rotuloPonto(p.chave, serie.agrupamento, true) }),
        h('td', { className: 'n', textContent: brl(p.recebido) }), h('td', { className: 'n', textContent: String(p.atendimentos) })))));

      cardSerie.replaceChildren(
        h('div', { className: 'cab' }, h('h3', { textContent: (dinheiro ? 'Receita ' : 'Atendimentos ') + titulo }),
          segmentado([['recebido', 'Receita'], ['atendimentos', 'Atendimentos']], m, (novo) => { estado.metrica = novo; desenharSerie(); }, 'Métrica do gráfico')),
        max === 0 ? h('div', { className: 'dash-vazio', textContent: 'Sem movimento neste período.' }) : svg,
        detalhe,
        h('details', {}, h('summary', { textContent: 'Ver como tabela' }), h('div', { className: 'tabela-rolavel' }, tabela)));
      mostrarDetalhe();
    }


    function desenharRosca() {
      const { status } = estado.dados;
      const visiveis = STATUS.filter((st) => !estado.ocultos.has(st.chave));
      const total = visiveis.reduce((acc, st) => acc + status[st.chave], 0);
      const geral = STATUS.reduce((acc, st) => acc + status[st.chave], 0);
      const svg = s('svg', { viewBox: '0 0 200 200', role: 'img', 'aria-label': 'Consultas por status' });
      const CX = 100, CY = 100, RE = 84, RI = 54;
      const numero = s('text', { class: 'centro-num', x: CX, y: CY + 4, 'text-anchor': 'middle' }, String(total));
      const legendaCentro = s('text', { class: 'centro-txt', x: CX, y: CY + 22, 'text-anchor': 'middle' }, 'consultas');
      const fatias = [];

      if (total === 0) {
        svg.append(s('circle', { cx: CX, cy: CY, r: (RE + RI) / 2, fill: 'none', stroke: '#e6e9ec', 'stroke-width': RE - RI }));
      } else {
        let ang = -Math.PI / 2;
        for (const st of visiveis) {
          const qtd = status[st.chave];
          if (qtd === 0) continue;
          const fim = ang + (qtd / total) * Math.PI * 2;
          let el;
          if (qtd === total) {
            el = s('circle', { class: 'fatia', cx: CX, cy: CY, r: (RE + RI) / 2, fill: 'none', stroke: st.cor, 'stroke-width': RE - RI });
          } else {
            const p = (r, a) => `${CX + r * Math.cos(a)},${CY + r * Math.sin(a)}`;
            const grande = fim - ang > Math.PI ? 1 : 0;
            el = s('path', { class: 'fatia', fill: st.cor, stroke: '#fff', 'stroke-width': 2,
              d: `M${p(RE, ang)} A${RE},${RE} 0 ${grande} 1 ${p(RE, fim)} L${p(RI, fim)} A${RI},${RI} 0 ${grande} 0 ${p(RI, ang)} Z` });
          }
          const pct = ((qtd / total) * 100).toFixed(1).replace('.', ',') + '%';
          const entrar = (ev) => {
            fatias.forEach((f) => f.el.classList.toggle('apagada', f.el !== el));
            numero.textContent = String(qtd);
            legendaCentro.textContent = st.rotulo.toLowerCase();
            mostrarDica(st.rotulo, [['Consultas', String(qtd)], ['Do total', pct]], ev.clientX, ev.clientY);
          };
          el.addEventListener('pointermove', entrar);
          el.addEventListener('pointerleave', () => {
            fatias.forEach((f) => f.el.classList.remove('apagada'));
            numero.textContent = String(total);
            legendaCentro.textContent = 'consultas';
            esconderDica();
          });
          fatias.push({ el });
          svg.append(el);
          ang = fim;
        }
      }
      svg.append(numero, legendaCentro);

      const legenda = h('div', { className: 'dash-legenda' }, ...STATUS.map((st) => {
        const b = h('button', { type: 'button', onclick: () => {
          if (estado.ocultos.has(st.chave)) estado.ocultos.delete(st.chave); else estado.ocultos.add(st.chave);
          desenharRosca();
        } }, h('span', { className: 'cor' }), st.rotulo, h('b', { textContent: String(status[st.chave]) }));
        b.firstChild.style.background = st.cor;
        b.setAttribute('aria-pressed', String(!estado.ocultos.has(st.chave)));
        b.title = 'Clique para mostrar/ocultar';
        return b;
      }));
      rosca.replaceChildren(h('div', { className: 'cab' }, h('h3', { textContent: 'Consultas por status' })),
        geral === 0 ? h('div', { className: 'dash-vazio', textContent: 'Sem consultas neste período.' })
          : h('div', { className: 'dash-rosca' }, svg, legenda));
    }

    function desenharVets() {
      const m = estado.metricaVet;
      const dinheiro = m === 'recebido';
      const lista = [...estado.dados.veterinarios].sort((a, b) => b[m] - a[m] || a.nome.localeCompare(b.nome)).slice(0, 8);
      const max = Math.max(0, ...lista.map((v) => v[m]));
      const corpo = h('div', { className: 'dash-vets' }, ...lista.map((v) => {
        const linha = h('div', { className: 'dash-vet', tabIndex: 0 },
          h('span', { className: 'nome', textContent: v.nome, title: v.nome }),
          h('div', { className: 'area' }, h('div', { className: 'fio' }),
            h('span', { className: 'num', textContent: dinheiro ? brl(v.recebido) : String(v.atendimentos) })));
        linha.querySelector('.fio').style.width = (max > 0 ? (v[m] / max) * 70 : 0) + '%';
        const linhas = () => (dinheiro ? [['Recebido', brl(v.recebido)], ['Atendimentos', String(v.atendimentos)]]
          : [['Atendimentos', String(v.atendimentos)], ['Recebido', brl(v.recebido)]]);
        linha.addEventListener('pointermove', (ev) => mostrarDica(v.nome, linhas(), ev.clientX, ev.clientY));
        linha.addEventListener('pointerleave', esconderDica);
        linha.addEventListener('focus', () => { const c = linha.getBoundingClientRect(); mostrarDica(v.nome, linhas(), c.left + 140, c.top); });
        linha.addEventListener('blur', esconderDica);
        return linha;
      }));
      vets.replaceChildren(
        h('div', { className: 'cab' }, h('h3', { textContent: 'Por veterinário' }),
          segmentado([['recebido', 'Receita'], ['atendimentos', 'Atendimentos']], m, (novo) => { estado.metricaVet = novo; desenharVets(); }, 'Ordenar por')),
        lista.length === 0 ? h('div', { className: 'dash-vazio', textContent: 'Nenhum atendimento ou pagamento neste período.' }) : corpo);
    }

    async function carregar() {
      const meu = ++pedido;
      marcarChips();
      raiz.classList.add('carregando'); 
      erro.textContent = '';
      try {
        const q = `?inicio=${inicio.value}&fim=${fim.value}`;
        const [resumo, dados] = await Promise.all([api('/dashboard' + q), api('/dashboard/detalhes' + q)]);
        if (meu !== pedido) return;
        estado.resumo = resumo;
        estado.dados = dados;
        estado.sel = null;
        desenharKpis();
        desenharSerie();
        desenharRosca();
        desenharVets();
      } catch (e) {
        if (meu === pedido) erro.textContent = e.message;
      } finally {
        if (meu === pedido) raiz.classList.remove('carregando');
      }
    }

    aplicarPreset('30 dias');
  };
})();

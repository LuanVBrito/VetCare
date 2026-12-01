
from datetime import date, timedelta

from flask import jsonify, request

from transversal import db
from transversal.erros import ErroNegocio
from transversal.seguranca import ADMIN, exigir_perfil
from transversal.validacao import data_iso

MAX_DIAS = 3660
LIMITE_POR_DIA = 62  


def _periodo(inicio, fim):
    hoje = date.today()
    inicio = data_iso(inicio, "Início") if inicio else hoje.replace(day=1).isoformat()
    fim = data_iso(fim, "Fim") if fim else hoje.isoformat()
    if fim < inicio:
        raise ErroNegocio("O fim do período não pode ser antes do início", 400)
    d_ini, d_fim = date.fromisoformat(inicio), date.fromisoformat(fim)
    if (d_fim - d_ini).days + 1 > MAX_DIAS:
        raise ErroNegocio("O período máximo é de 10 anos", 400)
    return d_ini, d_fim


def _chaves(d_ini, d_fim, por_mes):

    if not por_mes:
        return [(d_ini + timedelta(days=i)).isoformat() for i in range((d_fim - d_ini).days + 1)]
    chaves, ano, mes = [], d_ini.year, d_ini.month
    while (ano, mes) <= (d_fim.year, d_fim.month):
        chaves.append(f"{ano:04d}-{mes:02d}")
        ano, mes = (ano + 1, 1) if mes == 12 else (ano, mes + 1)
    return chaves


def _totais(inicio, fim):
    recebido = db.consultar_um(
        "SELECT COALESCE(SUM(valor_centavos), 0) AS v FROM pagamentos WHERE data_pagamento BETWEEN ? AND ?",
        (inicio, fim))["v"]
    atendimentos = db.consultar_um(
        "SELECT COUNT(*) AS q FROM atendimentos a JOIN consultas c ON c.id = a.consulta_id "
        "WHERE c.data BETWEEN ? AND ?", (inicio, fim))["q"]
    status = _por_status(inicio, fim)
    return {"recebido": recebido / 100, "atendimentos": atendimentos,
            "consultas": sum(status.values()), "canceladas": status["CANCELADA"]}


def _por_status(inicio, fim):
    contagem = {"AGENDADA": 0, "REALIZADA": 0, "CANCELADA": 0}
    for linha in db.consultar(
            "SELECT status, COUNT(*) AS q FROM consultas WHERE data BETWEEN ? AND ? GROUP BY status", (inicio, fim)):
        contagem[linha["status"]] = linha["q"]
    return contagem


def _serie(inicio, fim, d_ini, d_fim):
    por_mes = (d_fim - d_ini).days + 1 > LIMITE_POR_DIA
    tamanho = 7 if por_mes else 10  # substr(data, 1, tamanho): AAAA-MM ou AAAA-MM-DD
    recebido = {l["k"]: l["v"] for l in db.consultar(
        f"SELECT substr(data_pagamento, 1, {tamanho}) AS k, SUM(valor_centavos) AS v FROM pagamentos "
        "WHERE data_pagamento BETWEEN ? AND ? GROUP BY k", (inicio, fim))}
    atendimentos = {l["k"]: l["q"] for l in db.consultar(
        f"SELECT substr(c.data, 1, {tamanho}) AS k, COUNT(*) AS q FROM atendimentos a "
        "JOIN consultas c ON c.id = a.consulta_id WHERE c.data BETWEEN ? AND ? GROUP BY k", (inicio, fim))}
    return {
        "agrupamento": "mes" if por_mes else "dia",
        "pontos": [{"chave": k, "recebido": recebido.get(k, 0) / 100, "atendimentos": atendimentos.get(k, 0)}
                   for k in _chaves(d_ini, d_fim, por_mes)],
    }


def _por_veterinario(inicio, fim):
    linhas = db.consultar(
        "SELECT v.id, v.nome, "
        "(SELECT COUNT(*) FROM atendimentos a JOIN consultas c ON c.id = a.consulta_id "
        "  WHERE c.veterinario_id = v.id AND c.data BETWEEN ?1 AND ?2) AS atendimentos, "
        "(SELECT COALESCE(SUM(p.valor_centavos), 0) FROM pagamentos p JOIN consultas c ON c.id = p.consulta_id "
        "  WHERE c.veterinario_id = v.id AND p.data_pagamento BETWEEN ?1 AND ?2) AS centavos "
        "FROM veterinarios v", (inicio, fim))
    return [{"id": l["id"], "nome": l["nome"], "atendimentos": l["atendimentos"], "recebido": l["centavos"] / 100}
            for l in linhas if l["atendimentos"] or l["centavos"]]


def detalhes(inicio, fim):
    d_ini, d_fim = _periodo(inicio, fim)
    dias = (d_fim - d_ini).days + 1
    ant_fim = d_ini - timedelta(days=1)
    ant_ini = ant_fim - timedelta(days=dias - 1)
    ini, fi = d_ini.isoformat(), d_fim.isoformat()
    return {
        "inicio": ini,
        "fim": fi,
        "serie": _serie(ini, fi, d_ini, d_fim),
        "status": _por_status(ini, fi),
        "veterinarios": _por_veterinario(ini, fi),
        "totais": _totais(ini, fi),
        "anterior": {"inicio": ant_ini.isoformat(), "fim": ant_fim.isoformat(),
                     **_totais(ant_ini.isoformat(), ant_fim.isoformat())},
    }


def registrar(bp):
    """Acrescenta GET /api/dashboard/detalhes ao blueprint do dashboard (somente ADMINISTRADOR)."""

    @bp.get("/detalhes")
    @exigir_perfil(ADMIN)
    def rota_detalhes():
        return jsonify(detalhes(request.args.get("inicio"), request.args.get("fim")))

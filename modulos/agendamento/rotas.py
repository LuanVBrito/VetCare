from flask import Blueprint, jsonify, request

from modulos.agendamento.servico import servico
from transversal.crud import corpo_json
from transversal.seguranca import ADMIN, PERFIS, RECEPCIONISTA, exigir_perfil

bp = Blueprint("agendamento", __name__, url_prefix="/api/consultas")


@bp.get("")
@exigir_perfil(*PERFIS)
def agenda():
    return jsonify(servico.agenda(
        request.args.get("data"), request.args.get("visao"), request.args.get("veterinario_id")))


@bp.post("")
@exigir_perfil(ADMIN, RECEPCIONISTA)
def agendar():
    return jsonify(servico.criar(corpo_json())), 201


@bp.post("/<int:id>/cancelar")
@exigir_perfil(ADMIN, RECEPCIONISTA)
def cancelar(id):
    return jsonify(servico.cancelar(id))

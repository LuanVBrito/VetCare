from flask import Blueprint, jsonify

from modulos.prescricao.servico import servico
from transversal.crud import corpo_json
from transversal.seguranca import ADMIN, VETERINARIO, exigir_perfil

bp = Blueprint("prescricao", __name__, url_prefix="/api/atendimentos/<int:atendimento_id>/prescricoes")

CLINICO = (ADMIN, VETERINARIO)


@bp.get("")
@exigir_perfil(*CLINICO)
def listar(atendimento_id):
    return jsonify(servico.listar_por_atendimento(atendimento_id))


@bp.post("")
@exigir_perfil(*CLINICO)
def emitir(atendimento_id):
    return jsonify(servico.criar({**corpo_json(), "atendimento_id": atendimento_id})), 201

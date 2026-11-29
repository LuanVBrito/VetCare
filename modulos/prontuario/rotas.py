from flask import Blueprint, jsonify

from modulos.prontuario.servico import servico
from transversal.crud import corpo_json
from transversal.seguranca import ADMIN, VETERINARIO, exigir_perfil

bp = Blueprint("prontuario", __name__, url_prefix="/api")

CLINICO = (ADMIN, VETERINARIO)


@bp.post("/atendimentos")
@exigir_perfil(*CLINICO)
def registrar_atendimento():
    return jsonify(servico.criar(corpo_json())), 201


@bp.get("/animais/<int:animal_id>/prontuario")
@exigir_perfil(*CLINICO)
def prontuario(animal_id):
    return jsonify(servico.prontuario(animal_id))

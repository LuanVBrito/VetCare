from flask import Blueprint, jsonify, request

from modulos.vacinacao.servico import servico
from transversal.crud import corpo_json
from transversal.seguranca import ADMIN, VETERINARIO, exigir_perfil

bp = Blueprint("vacinacao", __name__, url_prefix="/api/vacinacoes")

# Informações clínicas: só Administrador e Veterinário
CLINICO = (ADMIN, VETERINARIO)


@bp.get("")
@exigir_perfil(*CLINICO)
def listar():
    return jsonify(servico.listar(request.args.get("animal_id")))


@bp.post("")
@exigir_perfil(*CLINICO)
def registrar():
    return jsonify(servico.criar(corpo_json())), 201

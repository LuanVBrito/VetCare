from flask import Blueprint, jsonify

from modulos.pagamentos.servico import servico
from transversal.crud import corpo_json
from transversal.seguranca import ADMIN, RECEPCIONISTA, exigir_perfil

bp = Blueprint("pagamentos", __name__, url_prefix="/api/pagamentos")

# Informações financeiras: Administrador e Recepcionista
FINANCEIRO = (ADMIN, RECEPCIONISTA)


@bp.get("")
@exigir_perfil(*FINANCEIRO)
def listar():
    return jsonify(servico.listar())


@bp.post("")
@exigir_perfil(*FINANCEIRO)
def registrar():
    return jsonify(servico.criar(corpo_json())), 201

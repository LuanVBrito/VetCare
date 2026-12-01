from flask import Blueprint, jsonify, request

from modulos.dashboard import servico
from transversal.seguranca import ADMIN, exigir_perfil

bp = Blueprint("dashboard", __name__, url_prefix="/api/dashboard")


@bp.get("")
@exigir_perfil(ADMIN)
def dashboard():
    return jsonify(servico.resumo(request.args.get("inicio"), request.args.get("fim")))

# Detalhes extras do dashboard interativo (gráficos)
from modulos.dashboard import graficos  # noqa: E402

graficos.registrar(bp)

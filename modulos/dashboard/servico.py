from datetime import date

from modulos.dashboard import repositorio
from transversal.erros import ErroNegocio
from transversal.validacao import data_iso


def resumo(inicio, fim):
    """REQ15: valores recebidos e quantidade de atendimentos em um período.

    Sem período informado, usa do primeiro dia do mês atual até hoje.
    """
    hoje = date.today()
    inicio = data_iso(inicio, "Início") if inicio else hoje.replace(day=1).isoformat()
    fim = data_iso(fim, "Fim") if fim else hoje.isoformat()
    if fim < inicio:
        raise ErroNegocio("O fim do período não pode ser antes do início", 400)
    return {
        "inicio": inicio,
        "fim": fim,
        "total_recebido": repositorio.total_recebido_centavos(inicio, fim) / 100,
        "quantidade_atendimentos": repositorio.quantidade_atendimentos(inicio, fim),
    }

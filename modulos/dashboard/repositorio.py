from transversal import db


def total_recebido_centavos(inicio, fim):
    linha = db.consultar_um(
        "SELECT COALESCE(SUM(valor_centavos), 0) AS total FROM pagamentos "
        "WHERE data_pagamento BETWEEN ? AND ?", (inicio, fim))
    return linha["total"]


def quantidade_atendimentos(inicio, fim):
    linha = db.consultar_um(
        "SELECT COUNT(*) AS quantidade FROM atendimentos atd "
        "JOIN consultas c ON c.id = atd.consulta_id WHERE c.data BETWEEN ? AND ?", (inicio, fim))
    return linha["quantidade"]

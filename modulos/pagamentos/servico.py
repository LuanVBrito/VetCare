from datetime import date

from modulos.agendamento.repositorio import repositorio as repo_consultas
from modulos.pagamentos.repositorio import repositorio
from transversal.crud import Servico
from transversal.erros import ErroNegocio
from transversal.validacao import data_iso, exigir_existente, valor_em_centavos


class ServicoPagamento(Servico):
    nome_entidade = "Pagamento"
    obrigatorios = ("consulta_id", "descricao", "valor")

    def validar(self, dados):
        """REQ14: registro de pagamento de uma consulta ou procedimento realizado."""
        super().validar(dados)
        consulta = exigir_existente(repo_consultas, dados["consulta_id"], "Consulta")
        if consulta["status"] == "CANCELADA":
            raise ErroNegocio("Consulta cancelada não pode receber pagamento", 409)
        dados["consulta_id"] = consulta["id"]
        dados["valor_centavos"] = valor_em_centavos(dados["valor"])
        if dados.get("data_pagamento"):
            dados["data_pagamento"] = data_iso(dados["data_pagamento"], "Data do pagamento")
        else:
            dados["data_pagamento"] = date.today().isoformat()


servico = ServicoPagamento(repositorio)

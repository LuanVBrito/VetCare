from datetime import date, timedelta

from modulos.agendamento.repositorio import repositorio
from modulos.animais.repositorio import repositorio as repo_animais
from modulos.veterinarios.repositorio import repositorio as repo_veterinarios
from transversal.crud import Servico
from transversal.erros import ErroNegocio
from transversal.validacao import data_iso, exigir_existente, hora, inteiro


class ServicoConsulta(Servico):
    nome_entidade = "Consulta"
    obrigatorios = ("animal_id", "veterinario_id", "data", "hora")

    def validar(self, dados):
        super().validar(dados)
        dados["data"] = data_iso(dados["data"])
        dados["hora"] = hora(dados["hora"])
        exigir_existente(repo_animais, dados["animal_id"], "Animal")
        exigir_existente(repo_veterinarios, dados["veterinario_id"], "Veterinário")

    def agenda(self, data, visao, veterinario_id):
        """REQ09: consulta por dia, semana (segunda a domingo) e/ou profissional."""
        inicio = fim = None
        if data:
            dia = date.fromisoformat(data_iso(data))
            if visao == "semana":
                segunda = dia - timedelta(days=dia.weekday())
                inicio, fim = segunda.isoformat(), (segunda + timedelta(days=6)).isoformat()
            elif visao in (None, "", "dia"):
                inicio = fim = dia.isoformat()
            else:
                raise ErroNegocio("Visão deve ser dia ou semana", 400)
        profissional = inteiro(veterinario_id, "Veterinário") if veterinario_id else None
        return self.repo.listar(inicio, fim, profissional)

    def cancelar(self, id):
        """REQ08: só consultas agendadas podem ser canceladas."""
        consulta = self.obter(id)
        if consulta["status"] != "AGENDADA":
            raise ErroNegocio("Só é possível cancelar consultas agendadas", 409)
        self.repo.cancelar(id)
        return self.obter(id)


servico = ServicoConsulta(repositorio)

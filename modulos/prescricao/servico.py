from modulos.prescricao.repositorio import repositorio
from modulos.prontuario.repositorio import repositorio as repo_atendimentos
from transversal.crud import Servico
from transversal.erros import ErroNegocio
from transversal.validacao import exigir_existente


class ServicoPrescricao(Servico):
    nome_entidade = "Prescrição"
    obrigatorios = ("atendimento_id", "medicamento", "dosagem")

    def validar(self, dados):
        super().validar(dados)
        exigir_existente(repo_atendimentos, dados["atendimento_id"], "Atendimento")

    def listar_por_atendimento(self, atendimento_id):
        if repo_atendimentos.buscar(atendimento_id) is None:
            raise ErroNegocio("Atendimento não encontrado", 404)
        return self.repo.por_atendimento(atendimento_id)


servico = ServicoPrescricao(repositorio)

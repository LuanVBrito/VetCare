from modulos.agendamento.repositorio import repositorio as repo_consultas
from modulos.animais.repositorio import repositorio as repo_animais
from modulos.prescricao.servico import servico as servico_prescricao
from modulos.prontuario.repositorio import repositorio
from transversal.crud import Servico
from transversal.erros import ErroNegocio
from transversal.validacao import exigir_existente


class ServicoAtendimento(Servico):
    nome_entidade = "Atendimento"
    obrigatorios = ("consulta_id", "diagnostico")

    def validar(self, dados):

        super().validar(dados)
        consulta = exigir_existente(repo_consultas, dados["consulta_id"], "Consulta")
        if consulta["status"] == "CANCELADA":
            raise ErroNegocio("Consulta cancelada não pode ter atendimento", 409)
        if consulta["status"] == "REALIZADA":
            raise ErroNegocio("Esta consulta já tem atendimento registrado", 409)
        dados["consulta_id"] = consulta["id"]

    def prontuario(self, animal_id):

        animal = repo_animais.buscar(animal_id)
        if animal is None:
            raise ErroNegocio("Animal não encontrado", 404)
        atendimentos = self.repo.por_animal(animal_id)
        for atendimento in atendimentos:
            atendimento["prescricoes"] = servico_prescricao.listar_por_atendimento(atendimento["id"])
        return {"animal": animal, "atendimentos": atendimentos}


servico = ServicoAtendimento(repositorio)

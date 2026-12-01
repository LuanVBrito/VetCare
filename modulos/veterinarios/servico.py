from modulos.veterinarios.repositorio import repositorio
from transversal.crud import Servico
from transversal.erros import ErroNegocio


class ServicoVeterinario(Servico):
    nome_entidade = "Veterinário"
    obrigatorios = ("nome", "crmv", "telefone", "especialidade")

    def validar(self, dados):
        super().validar(dados)
        dados["especialidade"] = dados.get("especialidade") or None
        if dados["especialidade"] not in (None, "Clínico geral", "Dermatologia", "Ortopedia", "Cardiologia", "Oftalmologia", "Cirurgia", "Odontologia", "Felinos", "Animais silvestres"):
            raise ErroNegocio("Especialidade deve ser um dos listados", 400)

servico = ServicoVeterinario(repositorio)

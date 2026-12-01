from modulos.animais.repositorio import repositorio as repo_animais
from modulos.veterinarios.repositorio import repositorio as repo_veterinarios
from modulos.agendamento.servico import servico as servico_agendamento
from modulos.vacinacao.repositorio import repositorio
from transversal.crud import Servico
from transversal.erros import ErroNegocio
from transversal.validacao import data_iso, exigir_existente, hora, inteiro


class ServicoVacinacao(Servico):
    nome_entidade = "Vacinação"
    obrigatorios = ("animal_id", "veterinario_id", "tipo_vacina", "data_aplicacao", "hora")

    def validar(self, dados):
        super().validar(dados)
        exigir_existente(repo_animais, dados["animal_id"], "Animal")
        exigir_existente(repo_veterinarios, dados["veterinario_id"], "Veterinário")
        dados["data_aplicacao"] = data_iso(dados["data_aplicacao"], "Data de aplicação")
        dados["hora"] = hora(dados["hora"])
        proxima = dados.get("proxima_dose") or None
        if proxima:
            proxima = data_iso(proxima, "Próxima dose")
            if proxima < dados["data_aplicacao"]:
                raise ErroNegocio("A próxima dose não pode ser antes da aplicação", 400)
        dados["proxima_dose"] = proxima

    def criar(self, dados):
        vacinacao = super().criar(dados)

        servico_agendamento.criar({
            "animal_id": dados["animal_id"],
            "veterinario_id": dados["veterinario_id"],
            "data": dados["data_aplicacao"],
            "hora": dados["hora"],
            "tipo": "Vacinação",
            "observacoes": f"Aplicação: {dados['tipo_vacina']}",
        })

        if dados.get("proxima_dose"):
            servico_agendamento.criar({
                "animal_id": dados["animal_id"],
                "veterinario_id": dados["veterinario_id"],
                "data": dados["proxima_dose"],
                "hora": dados["hora"],
                "tipo": "Vacinação",
                "observacoes": f"Próxima dose: {dados['tipo_vacina']}",
            })

        return vacinacao

    def listar(self, animal_id=None):
        return self.repo.listar(inteiro(animal_id, "Animal") if animal_id else None)


servico = ServicoVacinacao(repositorio)

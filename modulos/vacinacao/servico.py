from modulos.animais.repositorio import repositorio as repo_animais
from modulos.vacinacao.repositorio import repositorio
from transversal.crud import Servico
from transversal.erros import ErroNegocio
from transversal.validacao import data_iso, exigir_existente, inteiro


class ServicoVacinacao(Servico):
    nome_entidade = "Vacinação"
    obrigatorios = ("animal_id", "tipo_vacina", "data_aplicacao")

    def validar(self, dados):
        super().validar(dados)
        exigir_existente(repo_animais, dados["animal_id"], "Animal")
        dados["data_aplicacao"] = data_iso(dados["data_aplicacao"], "Data de aplicação")
        proxima = dados.get("proxima_dose") or None
        if proxima:
            proxima = data_iso(proxima, "Próxima dose")
            if proxima < dados["data_aplicacao"]:
                raise ErroNegocio("A próxima dose não pode ser antes da aplicação", 400)
        dados["proxima_dose"] = proxima

    def listar(self, animal_id=None):
        return self.repo.listar(inteiro(animal_id, "Animal") if animal_id else None)


servico = ServicoVacinacao(repositorio)

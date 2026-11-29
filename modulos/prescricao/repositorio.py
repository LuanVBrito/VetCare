from transversal import db
from transversal.crud import Repositorio


class RepositorioPrescricao(Repositorio):
    def por_atendimento(self, atendimento_id):
        return db.consultar("SELECT * FROM prescricoes WHERE atendimento_id = ? ORDER BY id", (atendimento_id,))


repositorio = RepositorioPrescricao(
    "prescricoes", ["atendimento_id", "medicamento", "dosagem", "instrucoes"], ordem="id")

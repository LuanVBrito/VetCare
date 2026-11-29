from transversal import db
from transversal.crud import Repositorio

_SELECT = (
    "SELECT vc.id, vc.animal_id, a.nome AS animal_nome, vc.tipo_vacina, vc.data_aplicacao, vc.proxima_dose "
    "FROM vacinacoes vc JOIN animais a ON a.id = vc.animal_id"
)


class RepositorioVacinacao(Repositorio):
    def buscar(self, id):
        return db.consultar_um(_SELECT + " WHERE vc.id = ?", (id,))

    def listar(self, animal_id=None):
        if animal_id:
            return db.consultar(
                _SELECT + " WHERE vc.animal_id = ? ORDER BY vc.data_aplicacao DESC, vc.id DESC", (animal_id,))
        return db.consultar(_SELECT + " ORDER BY vc.data_aplicacao DESC, vc.id DESC")


repositorio = RepositorioVacinacao(
    "vacinacoes", ["animal_id", "tipo_vacina", "data_aplicacao", "proxima_dose"], ordem="data_aplicacao")

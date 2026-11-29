from transversal import db
from transversal.crud import Repositorio

_SELECT = (
    "SELECT c.id, c.data, c.hora, c.status, c.animal_id, a.nome AS animal_nome, "
    "t.nome AS tutor_nome, c.veterinario_id, v.nome AS veterinario_nome "
    "FROM consultas c "
    "JOIN animais a ON a.id = c.animal_id "
    "JOIN tutores t ON t.id = a.tutor_id "
    "JOIN veterinarios v ON v.id = c.veterinario_id"
)


class RepositorioConsulta(Repositorio):
    def buscar(self, id):
        return db.consultar_um(_SELECT + " WHERE c.id = ?", (id,))

    def listar(self, inicio=None, fim=None, veterinario_id=None):
        filtros, parametros = [], []
        if inicio:
            filtros.append("c.data >= ?")
            parametros.append(inicio)
        if fim:
            filtros.append("c.data <= ?")
            parametros.append(fim)
        if veterinario_id:
            filtros.append("c.veterinario_id = ?")
            parametros.append(veterinario_id)
        where = " WHERE " + " AND ".join(filtros) if filtros else ""
        return db.consultar(_SELECT + where + " ORDER BY c.data, c.hora, c.id", parametros)

    def cancelar(self, id):
        db.executar("UPDATE consultas SET status = 'CANCELADA' WHERE id = ?", (id,))


repositorio = RepositorioConsulta("consultas", ["animal_id", "veterinario_id", "data", "hora"], ordem="data")

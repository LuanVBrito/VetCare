from transversal import db
from transversal.crud import Repositorio

_SELECT = (
    "SELECT atd.id, atd.consulta_id, atd.diagnostico, atd.procedimentos, atd.observacoes, "
    "c.data, c.hora, c.animal_id, v.nome AS veterinario_nome "
    "FROM atendimentos atd "
    "JOIN consultas c ON c.id = atd.consulta_id "
    "JOIN veterinarios v ON v.id = c.veterinario_id"
)


class RepositorioAtendimento(Repositorio):
    def buscar(self, id):
        return db.consultar_um(_SELECT + " WHERE atd.id = ?", (id,))

    def criar(self, dados):
        return db.executar_lote([
            ("INSERT INTO atendimentos (consulta_id, diagnostico, procedimentos, observacoes) "
             "VALUES (?, ?, ?, ?)", [dados.get(c) for c in self.colunas]),
            ("UPDATE consultas SET status = 'REALIZADA' WHERE id = ?", (dados["consulta_id"],)),
        ])

    def por_animal(self, animal_id):
        return db.consultar(
            _SELECT + " WHERE c.animal_id = ? ORDER BY c.data DESC, c.hora DESC, atd.id DESC", (animal_id,))


repositorio = RepositorioAtendimento(
    "atendimentos", ["consulta_id", "diagnostico", "procedimentos", "observacoes"], ordem="id")

from transversal import db
from transversal.crud import Repositorio

_SELECT = (
    "SELECT p.id, p.consulta_id, c.data AS consulta_data, c.hora AS consulta_hora, "
    "a.nome AS animal_nome, t.nome AS tutor_nome, p.descricao, "
    "p.valor_centavos / 100.0 AS valor, p.data_pagamento "
    "FROM pagamentos p "
    "JOIN consultas c ON c.id = p.consulta_id "
    "JOIN animais a ON a.id = c.animal_id "
    "JOIN tutores t ON t.id = a.tutor_id"
)


class RepositorioPagamento(Repositorio):
    def buscar(self, id):
        return db.consultar_um(_SELECT + " WHERE p.id = ?", (id,))

    def listar(self):
        return db.consultar(_SELECT + " ORDER BY p.data_pagamento DESC, p.id DESC")


repositorio = RepositorioPagamento(
    "pagamentos", ["consulta_id", "descricao", "valor_centavos", "data_pagamento"], ordem="id")

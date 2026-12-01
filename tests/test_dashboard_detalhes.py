import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import criar_app  


class TesteDashboardDetalhes(unittest.TestCase):
    def setUp(self):
        self.arquivo = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        self.arquivo.close()
        self.c = criar_app({"DATABASE": self.arquivo.name, "TESTING": True}).test_client()
        r = self.c.post("/api/login", json={"email": "admin@vetcare.com", "senha": "admin123"})
        self.h = {"Authorization": "Bearer " + r.get_json()["token"]}
        tutor = self.post("/api/tutores", {"nome": "Maria", "cpf": "12345678901"})
        self.animal = self.post("/api/animais", {"nome": "Rex", "especie": "Cão", "tutor_id": tutor["id"]})
        self.ana = self.post("/api/veterinarios", {"nome": "Dra. Ana", "crmv": "BA-1"})
        self.paulo = self.post("/api/veterinarios", {"nome": "Dr. Paulo", "crmv": "BA-2"})

    def tearDown(self):
        os.unlink(self.arquivo.name)

    def post(self, caminho, dados, esperado=201):
        r = self.c.post(caminho, headers=self.h, json=dados)
        self.assertEqual(r.status_code, esperado, r.get_data(as_text=True))
        return r.get_json()

    def consulta(self, data, vet, atender=False, valor=None, cancelar=False):
        c = self.post("/api/consultas", {"animal_id": self.animal["id"], "veterinario_id": vet["id"],
                                         "data": data, "hora": "09:00"})
        if atender:
            self.post("/api/atendimentos", {"consulta_id": c["id"], "diagnostico": "Ok"})
        if valor:
            self.post("/api/pagamentos", {"consulta_id": c["id"], "descricao": "Consulta",
                                          "valor": valor, "data_pagamento": data})
        if cancelar:
            self.post(f"/api/consultas/{c['id']}/cancelar", {}, esperado=200)
        return c

    def detalhes(self, inicio, fim, headers=None):
        return self.c.get(f"/api/dashboard/detalhes?inicio={inicio}&fim={fim}", headers=headers or self.h)

    def test_serie_por_dia_com_dias_sem_movimento(self):
        self.consulta("2026-11-02", self.ana, atender=True, valor=100)
        self.consulta("2026-11-04", self.ana, atender=True, valor=50.5)
        d = self.detalhes("2026-11-01", "2026-11-05").get_json()
        self.assertEqual(d["serie"]["agrupamento"], "dia")
        pontos = d["serie"]["pontos"]
        self.assertEqual([p["chave"] for p in pontos], [f"2026-11-0{i}" for i in range(1, 6)])
        self.assertEqual([p["recebido"] for p in pontos], [0, 100, 0, 50.5, 0])
        self.assertEqual([p["atendimentos"] for p in pontos], [0, 1, 0, 1, 0])
        self.assertEqual(d["totais"]["recebido"], 150.5)

    def test_periodo_longo_agrupa_por_mes(self):
        self.consulta("2026-01-15", self.ana, atender=True, valor=80)
        self.consulta("2026-03-10", self.ana, atender=True, valor=20)
        d = self.detalhes("2026-01-01", "2026-12-31").get_json()
        self.assertEqual(d["serie"]["agrupamento"], "mes")
        pontos = d["serie"]["pontos"]
        self.assertEqual(len(pontos), 12)
        self.assertEqual(pontos[0], {"chave": "2026-01", "recebido": 80, "atendimentos": 1})
        self.assertEqual(pontos[2]["recebido"], 20)
        self.assertEqual(pontos[1]["recebido"], 0)

    def test_status_e_veterinarios(self):
        self.consulta("2026-11-02", self.ana, atender=True, valor=100)
        self.consulta("2026-11-03", self.paulo, atender=True, valor=300)
        self.consulta("2026-11-04", self.ana)
        self.consulta("2026-11-05", self.paulo, cancelar=True)
        d = self.detalhes("2026-11-01", "2026-11-30").get_json()
        self.assertEqual(d["status"], {"AGENDADA": 1, "REALIZADA": 2, "CANCELADA": 1})
        vets = {v["nome"]: v for v in d["veterinarios"]}
        self.assertEqual(vets["Dra. Ana"]["recebido"], 100)
        self.assertEqual(vets["Dr. Paulo"]["recebido"], 300)
        self.assertEqual(vets["Dr. Paulo"]["atendimentos"], 1)
        self.assertEqual(d["totais"]["consultas"], 4)
        self.assertEqual(d["totais"]["canceladas"], 1)

    def test_periodo_anterior_tem_mesmo_tamanho(self):
        self.consulta("2026-10-20", self.ana, atender=True, valor=40) 
        self.consulta("2026-11-10", self.ana, atender=True, valor=100) 
        d = self.detalhes("2026-11-01", "2026-11-30").get_json()
        self.assertEqual((d["anterior"]["inicio"], d["anterior"]["fim"]), ("2026-10-02", "2026-10-31"))
        self.assertEqual(d["anterior"]["recebido"], 40)
        self.assertEqual(d["totais"]["recebido"], 100)

    def test_periodo_sem_dados(self):
        d = self.detalhes("2026-11-01", "2026-11-07").get_json()
        self.assertEqual(len(d["serie"]["pontos"]), 7)
        self.assertEqual(d["veterinarios"], [])
        self.assertEqual(d["status"], {"AGENDADA": 0, "REALIZADA": 0, "CANCELADA": 0})

    def test_validacoes_e_permissoes(self):
        self.assertEqual(self.detalhes("2026-11-10", "2026-11-01").status_code, 400)
        self.assertEqual(self.detalhes("abc", "2026-11-01").status_code, 400)
        self.assertEqual(self.detalhes("1900-01-01", "2026-11-01").status_code, 400)
        self.assertEqual(self.c.get("/api/dashboard/detalhes").status_code, 401)
        self.post("/api/usuarios", {"nome": "R", "email": "r@x.com", "perfil": "RECEPCIONISTA", "senha": "segredo1"})
        tok = self.c.post("/api/login", json={"email": "r@x.com", "senha": "segredo1"}).get_json()["token"]
        self.assertEqual(self.detalhes("2026-11-01", "2026-11-02", {"Authorization": "Bearer " + tok}).status_code, 403)


if __name__ == "__main__":
    unittest.main()

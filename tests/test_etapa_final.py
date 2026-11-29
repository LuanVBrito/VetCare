import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import criar_app 


class TesteEtapaFinal(unittest.TestCase):
    def setUp(self):
        self.arquivo = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        self.arquivo.close()
        self.app = criar_app({"DATABASE": self.arquivo.name, "TESTING": True})
        self.c = self.app.test_client()
        self.admin = self.login("admin@vetcare.com", "admin123")
        self.recep = self.novo_usuario("RECEPCIONISTA", "r@x.com")
        self.vet = self.novo_usuario("VETERINARIO", "v@x.com")
        tutor = self.criar("/api/tutores", {"nome": "Maria", "cpf": "12345678901"})
        self.animal = self.criar("/api/animais", {"nome": "Rex", "especie": "Cão", "tutor_id": tutor["id"]})
        self.dra = self.criar("/api/veterinarios", {"nome": "Dra. Ana", "crmv": "BA-1"})
        self.dr = self.criar("/api/veterinarios", {"nome": "Dr. Paulo", "crmv": "BA-2"})

    def tearDown(self):
        os.unlink(self.arquivo.name)

    def login(self, email, senha):
        r = self.c.post("/api/login", json={"email": email, "senha": senha})
        self.assertEqual(r.status_code, 200, r.get_data(as_text=True))
        return {"Authorization": "Bearer " + r.get_json()["token"]}

    def novo_usuario(self, perfil, email):
        r = self.c.post("/api/usuarios", headers=self.admin,
                        json={"nome": perfil, "email": email, "perfil": perfil, "senha": "segredo1"})
        self.assertEqual(r.status_code, 201)
        return self.login(email, "segredo1")

    def criar(self, caminho, dados, headers=None, esperado=201):
        r = self.c.post(caminho, headers=headers or self.admin, json=dados)
        self.assertEqual(r.status_code, esperado, r.get_data(as_text=True))
        return r.get_json()

    def agendar(self, data="2026-11-02", hora="09:00", vet=None):
        return self.criar("/api/consultas", {
            "animal_id": self.animal["id"], "veterinario_id": (vet or self.dra)["id"],
            "data": data, "hora": hora}, self.recep)

    def atender(self, consulta, diagnostico="Gripe"):
        return self.criar("/api/atendimentos", {"consulta_id": consulta["id"], "diagnostico": diagnostico}, self.vet)


    def test_agendar_e_consultar_agenda(self):
        seg = self.agendar("2026-11-02", "10:00")           
        self.agendar("2026-11-02", "08:30")                
        self.agendar("2026-11-04", "09:00", self.dr)        
        self.agendar("2026-11-10", "09:00")                
        self.assertEqual(seg["status"], "AGENDADA")
        self.assertEqual(seg["animal_nome"], "Rex")
        self.assertEqual(seg["tutor_nome"], "Maria")

        def agenda(consulta):
            r = self.c.get("/api/consultas" + consulta, headers=self.vet)
            self.assertEqual(r.status_code, 200, r.get_data(as_text=True))
            return r.get_json()

        self.assertEqual(len(agenda("")), 4)
        dia = agenda("?data=2026-11-02")
        self.assertEqual([x["hora"] for x in dia], ["08:30", "10:00"]) 
        self.assertEqual(len(agenda("?data=2026-11-04&visao=semana")), 3) 
        self.assertEqual(len(agenda(f"?veterinario_id={self.dr['id']}")), 1)
        self.assertEqual(len(agenda(f"?data=2026-11-02&visao=semana&veterinario_id={self.dra['id']}")), 2)

    def test_agenda_filtros_invalidos(self):
        for consulta in ("?data=02/11/2026", "?data=2026-11-02&visao=mes", "?veterinario_id=abc"):
            r = self.c.get("/api/consultas" + consulta, headers=self.admin)
            self.assertEqual(r.status_code, 400, consulta)

    def test_agendar_validacoes_e_permissoes(self):
        base = {"animal_id": self.animal["id"], "veterinario_id": self.dra["id"], "data": "2026-11-02", "hora": "09:00"}
        self.criar("/api/consultas", {**base, "animal_id": 999}, esperado=400)
        self.criar("/api/consultas", {**base, "veterinario_id": 999}, esperado=400)
        self.criar("/api/consultas", {**base, "hora": "25:00"}, esperado=400)
        self.criar("/api/consultas", {**base, "data": "amanhã"}, esperado=400)
        self.criar("/api/consultas", {"animal_id": self.animal["id"]}, esperado=400)
        self.criar("/api/consultas", base, self.vet, esperado=403)   
        self.criar("/api/consultas", base, self.recep)               

    def test_cancelar_consulta(self):
        consulta = self.agendar()
        url = f"/api/consultas/{consulta['id']}/cancelar"
        self.assertEqual(self.c.post(url, headers=self.vet).status_code, 403)
        r = self.c.post(url, headers=self.recep)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.get_json()["status"], "CANCELADA")
        self.assertEqual(self.c.post(url, headers=self.recep).status_code, 409)  
        self.assertEqual(self.c.post("/api/consultas/999/cancelar", headers=self.recep).status_code, 404)

    def test_nao_cancela_consulta_realizada(self):
        consulta = self.agendar()
        self.atender(consulta)
        r = self.c.post(f"/api/consultas/{consulta['id']}/cancelar", headers=self.admin)
        self.assertEqual(r.status_code, 409)


    def test_atendimento_prontuario_e_prescricao(self):
        c1 = self.agendar("2026-11-02", "09:00")
        c2 = self.agendar("2026-11-09", "09:00")
        a1 = self.atender(c1, "Gripe")
        self.assertEqual(a1["data"], "2026-11-02")
        consulta = self.c.get("/api/consultas?data=2026-11-02", headers=self.vet).get_json()[0]
        self.assertEqual(consulta["status"], "REALIZADA")

        a2 = self.criar("/api/atendimentos", {"consulta_id": c2["id"], "diagnostico": "Retorno",
                                              "procedimentos": "Exame", "observacoes": "Melhorou"}, self.vet)
        pres = self.criar(f"/api/atendimentos/{a1['id']}/prescricoes",
                          {"medicamento": "Dipirona", "dosagem": "10 gotas", "instrucoes": "8 em 8 horas"}, self.vet)
        self.assertEqual(pres["medicamento"], "Dipirona")
        lista = self.c.get(f"/api/atendimentos/{a1['id']}/prescricoes", headers=self.vet).get_json()
        self.assertEqual(len(lista), 1)

        r = self.c.get(f"/api/animais/{self.animal['id']}/prontuario", headers=self.vet)
        self.assertEqual(r.status_code, 200)
        prontuario = r.get_json()
        self.assertEqual(prontuario["animal"]["nome"], "Rex")
        self.assertEqual([a["id"] for a in prontuario["atendimentos"]], [a2["id"], a1["id"]])  
        self.assertEqual(prontuario["atendimentos"][1]["prescricoes"][0]["dosagem"], "10 gotas")
        self.assertEqual(prontuario["atendimentos"][0]["prescricoes"], [])
        self.assertEqual(self.c.get("/api/animais/999/prontuario", headers=self.vet).status_code, 404)

    def test_atendimento_regras(self):
        consulta = self.agendar()
        self.criar("/api/atendimentos", {"consulta_id": consulta["id"]}, self.vet, esperado=400)        
        self.criar("/api/atendimentos", {"consulta_id": 999, "diagnostico": "x"}, self.vet, esperado=400)  
        self.criar("/api/atendimentos", {"consulta_id": consulta["id"], "diagnostico": "x"}, self.recep, esperado=403)
        self.atender(consulta)
        self.criar("/api/atendimentos", {"consulta_id": consulta["id"], "diagnostico": "x"}, self.vet, esperado=409)
        cancelada = self.agendar("2026-11-03")
        self.c.post(f"/api/consultas/{cancelada['id']}/cancelar", headers=self.recep)
        self.criar("/api/atendimentos", {"consulta_id": cancelada["id"], "diagnostico": "x"}, self.vet, esperado=409)

    def test_prescricao_regras(self):
        atendimento = self.atender(self.agendar())
        url = f"/api/atendimentos/{atendimento['id']}/prescricoes"
        self.criar(url, {"medicamento": "Dipirona"}, self.vet, esperado=400)         
        self.criar(url, {"medicamento": "Dipirona", "dosagem": "1"}, self.recep, esperado=403)
        self.criar("/api/atendimentos/999/prescricoes", {"medicamento": "A", "dosagem": "1"}, self.vet, esperado=400)
        self.assertEqual(self.c.get("/api/atendimentos/999/prescricoes", headers=self.vet).status_code, 404)

    def test_informacao_clinica_restrita(self):
        atendimento = self.atender(self.agendar())
        url_prontuario = f"/api/animais/{self.animal['id']}/prontuario"
        self.assertEqual(self.c.get(url_prontuario, headers=self.recep).status_code, 403)
        self.assertEqual(self.c.get(url_prontuario, headers=self.admin).status_code, 200)
        self.assertEqual(self.c.get(f"/api/atendimentos/{atendimento['id']}/prescricoes", headers=self.recep).status_code, 403)
        self.assertEqual(self.c.get("/api/vacinacoes", headers=self.recep).status_code, 403)
        self.assertEqual(self.c.get(url_prontuario).status_code, 401)

    def test_vacinacao(self):
        dados = {"animal_id": self.animal["id"], "tipo_vacina": "V10", "data_aplicacao": "2026-10-01",
                 "proxima_dose": "2027-10-01"}
        v1 = self.criar("/api/vacinacoes", dados, self.vet)
        self.assertEqual(v1["animal_nome"], "Rex")
        self.criar("/api/vacinacoes", {**dados, "tipo_vacina": "Raiva", "data_aplicacao": "2026-10-15",
                                       "proxima_dose": ""}, self.vet) 
        self.criar("/api/vacinacoes", {**dados, "proxima_dose": "2026-09-01"}, self.vet, esperado=400)
        self.criar("/api/vacinacoes", {**dados, "data_aplicacao": "ontem"}, self.vet, esperado=400)
        self.criar("/api/vacinacoes", {**dados, "animal_id": 999}, self.vet, esperado=400)
        self.criar("/api/vacinacoes", {**dados, "tipo_vacina": ""}, self.vet, esperado=400)
        self.criar("/api/vacinacoes", dados, self.recep, esperado=403)
        lista = self.c.get(f"/api/vacinacoes?animal_id={self.animal['id']}", headers=self.vet).get_json()
        self.assertEqual([v["tipo_vacina"] for v in lista], ["Raiva", "V10"]) 
        self.assertIsNone(lista[0]["proxima_dose"])

    def test_pagamentos(self):
        consulta = self.agendar()
        p = self.criar("/api/pagamentos", {"consulta_id": consulta["id"], "descricao": "Consulta",
                                           "valor": "50,50", "data_pagamento": "2026-11-05"}, self.recep)
        self.assertEqual(p["valor"], 50.5)
        self.assertEqual(p["animal_nome"], "Rex")
        sem_data = self.criar("/api/pagamentos", {"consulta_id": consulta["id"], "descricao": "Vacina", "valor": 30}, self.admin)
        self.assertEqual(len(sem_data["data_pagamento"]), 10) 
        base = {"consulta_id": consulta["id"], "descricao": "Consulta", "valor": 10}
        for invalido in ({"valor": 0}, {"valor": -5}, {"valor": "abc"}, {"valor": 99999999999}, {"consulta_id": 999},
                         {"descricao": ""}, {"data_pagamento": "hoje"}):
            self.criar("/api/pagamentos", {**base, **invalido}, esperado=400)
        self.criar("/api/pagamentos", base, self.vet, esperado=403)
        self.assertEqual(self.c.get("/api/pagamentos", headers=self.vet).status_code, 403)
        self.assertEqual(len(self.c.get("/api/pagamentos", headers=self.recep).get_json()), 2)

    def test_pagamento_de_consulta_cancelada(self):
        consulta = self.agendar()
        self.c.post(f"/api/consultas/{consulta['id']}/cancelar", headers=self.recep)
        self.criar("/api/pagamentos", {"consulta_id": consulta["id"], "descricao": "x", "valor": 10}, esperado=409)

    def test_dashboard(self):
        c1 = self.agendar("2026-11-02")
        c2 = self.agendar("2026-11-20")
        self.atender(c1)
        self.criar("/api/pagamentos", {"consulta_id": c1["id"], "descricao": "Consulta", "valor": "50,50",
                                       "data_pagamento": "2026-11-05"})
        self.criar("/api/pagamentos", {"consulta_id": c2["id"], "descricao": "Consulta", "valor": 100,
                                       "data_pagamento": "2026-11-20"})

        def resumo(consulta):
            return self.c.get("/api/dashboard" + consulta, headers=self.admin)

        r = resumo("?inicio=2026-11-01&fim=2026-11-10").get_json()
        self.assertEqual((r["total_recebido"], r["quantidade_atendimentos"]), (50.5, 1))
        r = resumo("?inicio=2026-11-01&fim=2026-11-30").get_json()
        self.assertEqual((r["total_recebido"], r["quantidade_atendimentos"]), (150.5, 1))
        r = resumo("?inicio=2026-12-01&fim=2026-12-31").get_json()
        self.assertEqual((r["total_recebido"], r["quantidade_atendimentos"]), (0, 0))
        self.assertEqual(resumo("").status_code, 200) 
        self.assertEqual(resumo("?inicio=2026-11-10&fim=2026-11-01").status_code, 400)
        self.assertEqual(resumo("?inicio=abc").status_code, 400)
        self.assertEqual(self.c.get("/api/dashboard", headers=self.recep).status_code, 403)
        self.assertEqual(self.c.get("/api/dashboard", headers=self.vet).status_code, 403)

    def test_vinculos_com_consultas(self):
        self.agendar()
        self.assertEqual(self.c.delete(f"/api/animais/{self.animal['id']}", headers=self.admin).status_code, 409)
        self.assertEqual(self.c.delete(f"/api/veterinarios/{self.dra['id']}", headers=self.admin).status_code, 409)
        self.assertEqual(self.c.delete(f"/api/veterinarios/{self.dr['id']}", headers=self.admin).status_code, 204)


if __name__ == "__main__":
    unittest.main()

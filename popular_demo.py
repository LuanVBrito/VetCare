
import datetime
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import criar_app 

TUTORES = [
    ("Luan", "11144477735", "(71) 99811-2233", "luan-luan@email.com", "Rua ondina, Salvador/BA"),
    ("Edson", "52998224725", "(71) 98822-3344", "edson.edson@email.com", "Av. Paralela, Salvador/BA"),
    ("Xiko", "39053344705", "(71) 99933-4455", "xiko@email.com", "Rua graça, Salvador/BA"),
    ("Jucelino", "86288366757", "(71) 98844-5566", "jucelino50-5@email.com", "Ferrovia - Salvador/BA"),
]

ANIMAIS = [
    ("Robsão", "Cão", "Salsicha", "M", "2019-03-12", 0),
    ("Agnaldo", "Cão", "Golden Retriever", "F", "2020-07-01", 1),
    ("Azerbaijão", "Gato", "Siamês", "F", "2021-01-20", 2),
    ("REsenha", "Cão", "Poodle", "M", "2018-11-05", 3),
]

VETERINARIOS = [
    ("Dr. J-Eskine", "CRMV-BA 1534", "Cirurgia", "(71) 3333-2222"),
    ("Dra. Ciranda Cirandinha", "CRMV-BA 1201", "Clínica geral", "(71) 3333-1111"),
    ("Dr. Bilola", "CRMV-BA 1877", "Dermatologia", "(71) 3333-3333"),
]

DIAGNOSTICOS = [
    ("Gastroenterite leve", "Hidratação e dieta leve", "Observar por 48h"),
    ("Otite externa", "Limpeza do conduto auditivo", "Retorno em 10 dias"),
    ("Dermatite alérgica", "Banho medicamentoso", "Evitar o alérgeno suspeito"),
    ("Check-up de rotina", "Exame clínico completo", "Animal saudável"),
    ("Verminose", "Vermifugação", "Repetir a dose em 15 dias"),
    ("Gengivite", "Profilaxia dentária", "Escovação diária"),
]
PRESCRICOES = [
    ("Metronidazol", "250 mg a cada 12h", "Por 5 dias, junto com a comida"),
    ("Omeprazol", "10 mg a cada 24h", "Em jejum, por 7 dias"),
    ("Prednisolona", "5 mg a cada 24h", "Reduzir a dose gradualmente"),
    ("Drontal Plus", "1 comprimido por 10 kg", "Dose única, repetir em 15 dias"),
]

CONSULTAS = [
    (6, "09:00", 0, 0, "realizada"),
    (4, "10:30", 1, 1, "realizada"),
    (3, "14:00", 2, 2, "cancelada"),
    (1, "08:30", 3, 0, "realizada"),
    (-2, "15:00", 0, 1, "agendada"),
]
VACINAS = ["V10 (polivalente)", "Antirrábica", "V4 (tríplice felina)", "Gripe canina", "Giárdia"]
VALORES = [80, 120, 150, 180, 250, 350]
HORAS = [f"{h:02d}:{m}" for h in range(8, 18) for m in ("00", "30")]


class Demo:
    def __init__(self):
        self.c = criar_app().test_client()
        r = self.c.post("/api/login", json={"email": "admin@vetcare.com", "senha": os.environ.get("VETCARE_ADMIN_SENHA", "admin123")})
        if r.status_code != 200:
            sys.exit("Não consegui entrar como administrador. Se você mudou a senha do admin, defina VETCARE_ADMIN_SENHA.")
        self.h = {"Authorization": "Bearer " + r.get_json()["token"]}

    def post(self, caminho, dados):
        r = self.c.post(caminho, headers=self.h, json=dados)
        if r.status_code not in (200, 201):
            sys.exit(f"Erro ao cadastrar em {caminho}: {r.get_json()}")
        return r.get_json()

    def tentar(self, caminho, dados):
        r = self.c.post(caminho, headers=self.h, json=dados)
        return r.get_json() if r.status_code in (200, 201) else (None, r.get_json())

    def consulta(self, dados):
        resp = self.tentar("/api/consultas", dados)
        if isinstance(resp, dict):
            return resp
        erro = (resp[1] or {}).get("erro", "")
        if "tipo" in erro.lower():
            for tipo in ("CONSULTA", "Consulta", "ROTINA", "Rotina"):
                resp = self.tentar("/api/consultas", {**dados, "tipo": tipo})
                if isinstance(resp, dict):
                    return resp
            sys.exit(f"A consulta exige o campo 'tipo' e não achei um valor aceito. Erro: {erro}")
        return None


def listar(demo, caminho):
    return demo.c.get(caminho, headers=demo.h).get_json()


def especialidades_aceitas(original):

    raiz = os.path.dirname(os.path.abspath(__file__))
    candidatas = [original]
    for pasta in ("modulos/veterinarios", "transversal"):
        for nome in sorted(os.listdir(os.path.join(raiz, pasta))):
            if nome.endswith(".py"):
                with open(os.path.join(raiz, pasta, nome), encoding="utf-8") as f:
                    for achada in re.findall(r"[\"']([^\"'\n]{4,40})[\"']", f.read()):
                        if achada[0].isupper() and re.fullmatch(r"[A-Za-zÀ-ÿ][A-Za-zÀ-ÿ \-]+", achada):
                            candidatas.append(achada)
    return list(dict.fromkeys(candidatas)) + [None]


def criar_veterinario(demo, nome, crmv, especialidade, telefone, usadas):
    candidatas = especialidades_aceitas(especialidade)
    candidatas.sort(key=lambda c: c in usadas)
    for esp in candidatas:
        dados = {"nome": nome, "crmv": crmv, "telefone": telefone}
        if esp:
            dados["especialidade"] = esp
        resp = demo.tentar("/api/veterinarios", dados)
        if isinstance(resp, dict):
            usadas.add(esp)
            return resp
        if "especialidade" not in (resp[1] or {}).get("erro", "").lower():
            sys.exit(f"Erro ao cadastrar veterinário: {resp[1]}")
    sys.exit("Não achei uma especialidade aceita pelo cadastro de veterinários. Me mande o arquivo modulos/veterinarios/servico.py.")


def main():
    demo = Demo()
    if any(str(p.get("descricao", "")).startswith("Consulta: ") for p in listar(demo, "/api/pagamentos")):
        sys.exit("Os dados de demonstração já existem neste banco. Para recomeçar, apague o vetcare.db e rode de novo.")

    rnd = random.Random(7)
    hoje = datetime.date.today()

    por_cpf = {t["cpf"]: t for t in listar(demo, "/api/tutores")}
    tutores = [por_cpf.get(t[1]) or demo.post("/api/tutores", dict(zip(("nome", "cpf", "telefone", "email", "endereco"), t)))
               for t in TUTORES]
    por_animal = {(a["nome"], a["tutor_id"]): a for a in listar(demo, "/api/animais")}
    animais = [por_animal.get((n, tutores[i]["id"])) or demo.post(
        "/api/animais", {"nome": n, "especie": e, "raca": r, "sexo": s, "data_nascimento": nasc, "tutor_id": tutores[i]["id"]})
        for n, e, r, s, nasc, i in ANIMAIS]
    por_crmv = {v["crmv"]: v for v in listar(demo, "/api/veterinarios")}
    usadas = set()
    vets = [por_crmv.get(crmv) or criar_veterinario(demo, nome, crmv, esp, tel, usadas)
            for nome, crmv, esp, tel in VETERINARIOS]

    n_cons = n_atend = n_pag = n_canc = n_presc = 0
    for i, (dias, hora, ia, iv, situacao) in enumerate(CONSULTAS[:5]):
        dia = hoje - datetime.timedelta(days=dias)
        c = demo.consulta({"animal_id": animais[ia]["id"], "veterinario_id": vets[iv]["id"],
                           "data": dia.isoformat(), "hora": hora})
        if c is None:
            print(f"Aviso: não consegui agendar {animais[ia]['nome']} em {dia} {hora} (horário ocupado?)")
            continue
        n_cons += 1
        if situacao == "cancelada":
            demo.post(f"/api/consultas/{c['id']}/cancelar", {})
            n_canc += 1
        elif situacao == "realizada":
            diag, proc, obs = DIAGNOSTICOS[i % len(DIAGNOSTICOS)]
            a = demo.post("/api/atendimentos", {"consulta_id": c["id"], "diagnostico": diag, "procedimentos": proc, "observacoes": obs})
            n_atend += 1
            if i % 2 == 0:
                med, dose, instr = PRESCRICOES[i % len(PRESCRICOES)]
                demo.post(f"/api/atendimentos/{a['id']}/prescricoes", {"medicamento": med, "dosagem": dose, "instrucoes": instr})
                n_presc += 1
            demo.post("/api/pagamentos", {"consulta_id": c["id"], "descricao": "Consulta: " + diag,
                                          "valor": VALORES[i % len(VALORES)], "data_pagamento": dia.isoformat()})
            n_pag += 1

    n_vac = 0
    for animal in animais:
        for _ in range(rnd.choice([1, 2])):
            aplicada = hoje - datetime.timedelta(days=rnd.randint(20, 300))
            demo.post("/api/vacinacoes", {"animal_id": animal["id"], "tipo_vacina": rnd.choice(VACINAS),
                                          "data_aplicacao": aplicada.isoformat(),
                                          "proxima_dose": (aplicada + datetime.timedelta(days=365)).isoformat()})
            n_vac += 1

    print("Dados de demonstração criados:")
    print(f"  {len(tutores)} tutores, {len(animais)} animais, {len(vets)} veterinários")
    print(f"  {n_cons} consultas ({n_atend} realizadas, {n_canc} canceladas, o resto agendadas)")
    print(f"  {n_pag} pagamentos, {n_presc} prescrições, {n_vac} vacinações")
    print("Agora rode: python app.py  (login: admin@vetcare.com / admin123)")


if __name__ == "__main__":
    main()

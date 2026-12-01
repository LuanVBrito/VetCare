import os
import sqlite3

from flask import current_app, g
from werkzeug.security import generate_password_hash

ESQUEMA = """
CREATE TABLE IF NOT EXISTS usuarios (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    nome       TEXT NOT NULL,
    email      TEXT NOT NULL UNIQUE,
    senha_hash TEXT NOT NULL,
    perfil     TEXT NOT NULL CHECK (perfil IN ('ADMINISTRADOR','RECEPCIONISTA','VETERINARIO'))
);
CREATE TABLE IF NOT EXISTS tutores (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    nome     TEXT NOT NULL,
    cpf      TEXT NOT NULL UNIQUE,
    telefone TEXT NOT NULL UNIQUE,
    email    TEXT,
    endereco TEXT
);
CREATE TABLE IF NOT EXISTS veterinarios (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    nome         TEXT NOT NULL,
    crmv         TEXT NOT NULL UNIQUE,
    especialidade TEXT CHECK (especialidade IN ('Clínico geral', 'Dermatologia', 'Ortopedia', 'Cardiologia', 'Oftalmologia', 'Cirurgia', 'Odontologia', 'Felinos', 'Animais silvestres')),
    telefone     TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS animais (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    nome            TEXT NOT NULL,
    especie         TEXT CHECK (especie IN ('Cão','Gato','Coelho','Hamster','Ave')),
    raca            TEXT,
    sexo            TEXT CHECK (sexo IN ('M','F')),
    data_nascimento TEXT,
    tutor_id        INTEGER NOT NULL REFERENCES tutores(id) ON DELETE RESTRICT
);
CREATE TABLE IF NOT EXISTS consultas (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    animal_id      INTEGER NOT NULL REFERENCES animais(id) ON DELETE RESTRICT,
    veterinario_id INTEGER NOT NULL REFERENCES veterinarios(id) ON DELETE RESTRICT,
    data           TEXT NOT NULL,
    hora           TEXT NOT NULL,
    tipo           TEXT CHECK (tipo IN ('Consulta','Retorno','Vacinação','Cirurgia','Internação','Castração')),
    status         TEXT NOT NULL DEFAULT 'AGENDADA' CHECK (status IN ('AGENDADA','CANCELADA','REALIZADA'))
);
CREATE INDEX IF NOT EXISTS idx_consultas_data ON consultas(data);
CREATE INDEX IF NOT EXISTS idx_consultas_animal ON consultas(animal_id);
CREATE TABLE IF NOT EXISTS atendimentos (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    consulta_id   INTEGER NOT NULL UNIQUE REFERENCES consultas(id) ON DELETE RESTRICT,
    diagnostico   TEXT NOT NULL,
    procedimentos TEXT,
    observacoes   TEXT
);
CREATE TABLE IF NOT EXISTS prescricoes (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    atendimento_id INTEGER NOT NULL REFERENCES atendimentos(id) ON DELETE RESTRICT,
    medicamento    TEXT NOT NULL,
    dosagem        TEXT NOT NULL,
    instrucoes     TEXT
);
CREATE TABLE IF NOT EXISTS vacinacoes (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    animal_id       INTEGER NOT NULL REFERENCES animais(id) ON DELETE RESTRICT,
    tipo_vacina     TEXT NOT NULL,
    data_aplicacao  TEXT NOT NULL,
    proxima_dose    TEXT
);
CREATE TABLE IF NOT EXISTS pagamentos (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    consulta_id    INTEGER NOT NULL REFERENCES consultas(id) ON DELETE RESTRICT,
    descricao      TEXT NOT NULL,
    valor_centavos INTEGER NOT NULL CHECK (valor_centavos > 0),
    data_pagamento TEXT NOT NULL
);
"""


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(_erro=None):
    conexao = g.pop("db", None)
    if conexao is not None:
        conexao.close()


def consultar(sql, parametros=()):
    return [dict(linha) for linha in get_db().execute(sql, parametros).fetchall()]


def consultar_um(sql, parametros=()):
    linha = get_db().execute(sql, parametros).fetchone()
    return dict(linha) if linha else None


def executar(sql, parametros=()):
    conexao = get_db()
    try:
        cursor = conexao.execute(sql, parametros)
        conexao.commit()
    except Exception:
        conexao.rollback()
        raise
    return cursor.lastrowid


def executar_lote(comandos):
    conexao = get_db()
    primeiro = None
    try:
        for posicao, (sql, parametros) in enumerate(comandos):
            cursor = conexao.execute(sql, parametros)
            if posicao == 0:
                primeiro = cursor.lastrowid
        conexao.commit()
    except Exception:
        conexao.rollback()
        raise
    return primeiro


def init_db(app):
    with app.app_context():
        conexao = get_db()
        conexao.executescript(ESQUEMA)
        if conexao.execute("SELECT COUNT(*) FROM usuarios").fetchone()[0] == 0:
            senha = os.environ.get("VETCARE_ADMIN_SENHA", "admin123")
            conexao.execute(
                "INSERT INTO usuarios (nome, email, senha_hash, perfil) VALUES (?, ?, ?, ?)",
                ("Administrador", "admin@vetcare.com", generate_password_hash(senha), "ADMINISTRADOR"),
            )
            conexao.commit()

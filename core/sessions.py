"""Sessões de preenchimento na tela, guardadas em SQLite.

A pasta padrão é dados_sessoes/ (mude com a variável de ambiente SIPREM_DATA_DIR).
As chaves são guardadas só como hash. Sessões sem uso são apagadas após RETENTION_DAYS.
"""

from __future__ import annotations

import hashlib
import hmac
import io
import json
import os
import secrets
import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path

import numpy as np
import openpyxl

from .data_loader import CRITERIA
from .i18n import LEVEL_LABELS, SAATY_LABELS

N_CRIT = len(CRITERIA)
MAX_REQUIREMENTS = 500
MAX_EXPERTS = 60
MAX_TEXT = 500
RETENTION_DAYS = 90
_ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"      # sem caracteres parecidos (0/O, 1/I/L)


def _data_dir():
    base = os.environ.get("SIPREM_DATA_DIR")
    path = Path(base) if base else Path(__file__).resolve().parents[1] / "dados_sessoes"
    path.mkdir(parents=True, exist_ok=True)
    return path


@contextmanager
def _db():
    con = sqlite3.connect(_data_dir() / "sessoes.db", timeout=15)
    con.row_factory = sqlite3.Row
    try:
        con.execute("PRAGMA foreign_keys = ON")
        con.execute("""CREATE TABLE IF NOT EXISTS sessions(
            code TEXT PRIMARY KEY, key_hash TEXT NOT NULL, title TEXT NOT NULL,
            requirements TEXT NOT NULL, next_no INTEGER NOT NULL DEFAULT 1, touched REAL NOT NULL)""")
        con.execute("""CREATE TABLE IF NOT EXISTS responses(
            code TEXT NOT NULL REFERENCES sessions(code) ON DELETE CASCADE, no INTEGER NOT NULL,
            name TEXT NOT NULL, name_norm TEXT NOT NULL, key_hash TEXT NOT NULL,
            judgments TEXT NOT NULL, evaluations TEXT NOT NULL,
            submitted INTEGER NOT NULL DEFAULT 0, updated REAL NOT NULL,
            PRIMARY KEY(code, no), UNIQUE(code, name_norm))""")
        with con:
            yield con
    finally:
        con.close()


def _token(n):
    return "".join(secrets.choice(_ALPHABET) for _ in range(n))


def _norm(text):
    return "".join(ch for ch in str(text).upper() if ch.isalnum())


def _hash(key):
    return hashlib.sha256(_norm(key).encode()).hexdigest()


def _same(key, stored):
    return hmac.compare_digest(_hash(key), stored)


def pretty(token):
    """ABCD2345 -> ABCD-2345."""
    token = _norm(token)
    return "-".join(token[i:i + 4] for i in range(0, len(token), 4))


# ---------------------------------------------------------------- sessão
def create_session(title, requirements):
    """requirements: lista de (id, descrição). Devolve (código, chave do coordenador)."""
    reqs = [[str(a)[:60], str(b)[:MAX_TEXT]] for a, b in requirements]
    if not 2 <= len(reqs) <= MAX_REQUIREMENTS:
        raise ValueError("quantidade de requisitos inválida")
    if len({r[0] for r in reqs}) != len(reqs):
        raise ValueError("IDs repetidos")
    code, key = _token(8), _token(12)
    now = time.time()
    with _db() as con:
        con.execute("DELETE FROM sessions WHERE touched < ?", (now - RETENTION_DAYS * 86400,))
        con.execute("INSERT INTO sessions(code, key_hash, title, requirements, touched) VALUES(?,?,?,?,?)",
                    (code, _hash(key), str(title).strip()[:120], json.dumps(reqs, ensure_ascii=False), now))
    return code, key


def get_session(code):
    with _db() as con:
        row = con.execute("SELECT code, title, requirements FROM sessions WHERE code = ?", (_norm(code),)).fetchone()
    if row is None:
        return None
    return {"code": row["code"], "title": row["title"], "requirements": json.loads(row["requirements"])}


def check_coordinator(code, key):
    with _db() as con:
        row = con.execute("SELECT key_hash FROM sessions WHERE code = ?", (_norm(code),)).fetchone()
    return row is not None and _same(key, row["key_hash"])


def delete_session(code):
    with _db() as con:
        con.execute("DELETE FROM sessions WHERE code = ?", (_norm(code),))


# ---------------------------------------------------------------- respostas
class NameTaken(ValueError):
    pass


class SessionFull(ValueError):
    pass


def join(code, name):
    """Cria a resposta de um especialista. Devolve (número, chave pessoal)."""
    code, name = _norm(code), " ".join(str(name).split())[:80]
    key = _token(8)
    with _db() as con:
        con.execute("BEGIN IMMEDIATE")
        row = con.execute("SELECT requirements, next_no FROM sessions WHERE code = ?", (code,)).fetchone()
        if row is None:
            raise KeyError(code)
        if con.execute("SELECT COUNT(*) FROM responses WHERE code = ?", (code,)).fetchone()[0] >= MAX_EXPERTS:
            raise SessionFull(code)
        n = len(json.loads(row["requirements"]))
        no = row["next_no"]
        try:
            con.execute("INSERT INTO responses(code, no, name, name_norm, key_hash, judgments, evaluations, updated) "
                        "VALUES(?,?,?,?,?,?,?,?)",
                        (code, no, name, name.casefold(), _hash(key),
                         json.dumps([1] + [None] * (N_CRIT - 1)), json.dumps([[None] * N_CRIT] * n), time.time()))
        except sqlite3.IntegrityError as exc:
            raise NameTaken(name) from exc
        con.execute("UPDATE sessions SET next_no = ?, touched = ? WHERE code = ?", (no + 1, time.time(), code))
    return no, key


def _response(row):
    return {"no": row["no"], "label": f"E{row['no']}", "name": row["name"],
            "judgments": json.loads(row["judgments"]), "evaluations": json.loads(row["evaluations"]),
            "submitted": bool(row["submitted"]), "updated": row["updated"]}


def open_response(code, key):
    """Resposta que pertence à chave pessoal, ou None."""
    with _db() as con:
        rows = con.execute("SELECT * FROM responses WHERE code = ?", (_norm(code),)).fetchall()
    for row in rows:
        if _same(key, row["key_hash"]):
            return _response(row)
    return None


def list_responses(code):
    with _db() as con:
        rows = con.execute("SELECT * FROM responses WHERE code = ? ORDER BY no", (_norm(code),)).fetchall()
    return [_response(r) for r in rows]


def count_missing(judgments, evaluations):
    return sum(v is None for v in judgments) + sum(v is None for row in evaluations for v in row)


def _valid(value, top):
    return value is None or (isinstance(value, int) and 1 <= value <= top)


def save_response(code, key, judgments, evaluations, submit):
    """Salva rascunho ou envia. Devolve False se a resposta não existe mais."""
    code = _norm(code)
    current = open_response(code, key)
    if current is None:
        return False
    if len(judgments) != N_CRIT or judgments[0] != 1 or not all(_valid(v, 9) for v in judgments):
        raise ValueError("julgamentos inválidos")
    if len(evaluations) != len(current["evaluations"]) or not all(
            len(r) == N_CRIT and all(_valid(v, 7) for v in r) for r in evaluations):
        raise ValueError("avaliações inválidas")
    if submit and count_missing(judgments, evaluations):
        raise ValueError("resposta incompleta")
    now = time.time()
    with _db() as con:
        cur = con.execute("UPDATE responses SET judgments=?, evaluations=?, submitted=?, updated=? WHERE code=? AND no=?",
                          (json.dumps(judgments), json.dumps(evaluations), int(submit), now, code, current["no"]))
        con.execute("UPDATE sessions SET touched=? WHERE code=?", (now, code))
    return cur.rowcount == 1


def delete_response(code, no):
    with _db() as con:
        con.execute("DELETE FROM responses WHERE code = ? AND no = ?", (_norm(code), int(no)))


# ---------------------------------------------------------------- planilhas
def _text(cell, value):
    """Grava como texto, para que '=...' não vire fórmula no Excel."""
    cell.value = value
    if isinstance(value, str):
        cell.data_type = "s"


def build_workbooks(requirements, responses, lang="pt"):
    """Junta as respostas nas duas planilhas que o SiPREM já sabe ler."""
    levels, saaty = LEVEL_LABELS[lang], SAATY_LABELS[lang]
    first = ["ID", "Descrição"] if lang == "pt" else ["ID", "Description"]
    heads = CRITERIA if lang == "pt" else ["Impact", "Cost", "NATIONAL IMPLEMENTATION CAPABILITY", "Schedule", "VerifRisk"]
    wa, wf = openpyxl.Workbook(), openpyxl.Workbook()
    wa.remove(wa.active)
    wf.remove(wf.active)
    for resp in responses:
        ws = wa.create_sheet(resp["label"])
        ws.append(first + list(heads))
        for i, ((rid, desc), row) in enumerate(zip(requirements, resp["evaluations"]), start=2):
            for c, v in enumerate([rid, desc or "-"] + [levels[v - 1] for v in row], start=1):
                _text(ws.cell(row=i, column=c), v)
        ws.freeze_panes = "C2"
        for letter, width in zip("ABCDEFG", (10, 60, 20, 20, 24, 20, 20)):
            ws.column_dimensions[letter].width = width

        ws = wf.create_sheet(resp["label"])
        ws["A1"] = "FAHP-Express"
        for c, h in enumerate(heads, start=2):
            ws.cell(row=3, column=c, value=h)
        ws["A4"] = heads[0]
        for c, v in enumerate(resp["judgments"], start=2):
            ws.cell(row=4, column=c, value=saaty[v - 1])
        for letter in "ABCDEF":
            ws.column_dimensions[letter].width = 34
    out = []
    for wb in (wa, wf):
        buf = io.BytesIO()
        wb.save(buf)
        out.append(buf.getvalue())
    return tuple(out)


def parse_requirements(text):
    """'ID; descrição' por linha. Linhas sem ';' ou tabulação recebem R1, R2..."""
    out = []
    for line in str(text).splitlines():
        line = line.strip()
        if not line:
            continue
        for sep in (";", "\t"):
            if sep in line:
                rid, desc = (p.strip() for p in line.split(sep, 1))
                break
        else:
            rid, desc = "", line
        out.append([rid or f"R{len(out) + 1}", desc])
    return out


def read_requirements_file(content):
    """ID e descrição das duas primeiras colunas da primeira aba (primeira linha = cabeçalho)."""
    ws = openpyxl.load_workbook(io.BytesIO(content), read_only=True, data_only=True).worksheets[0]
    out = []
    for row in ws.iter_rows(min_row=2, max_col=2, values_only=True):
        row = tuple(row) + (None,) * (2 - len(row))
        if row[0] is None and row[1] is None:
            continue
        rid = str(row[0]).strip() if row[0] is not None else f"R{len(out) + 1}"
        out.append([rid, str(row[1]).strip() if row[1] is not None else ""])
    return out

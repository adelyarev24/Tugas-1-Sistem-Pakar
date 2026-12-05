"""Memuat dan memvalidasi basis pengetahuan dari file JSON."""
import json
from pathlib import Path

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "knowledge_base" / "rules.json"


class KnowledgeBaseError(ValueError):
    """Basis pengetahuan tidak konsisten."""


def load_knowledge_base(path=DEFAULT_PATH):
    with open(path, encoding="utf-8") as file:
        kb = json.load(file)
    validate(kb)
    return kb


def validate(kb):
    """Pastikan aturan hanya memakai kode yang dikenal dan urutannya benar."""
    symptoms = {item["kode"] for item in kb["gejala"]}
    intermediates = set(kb["fakta_antara"])
    causes = {item["kode"] for item in kb["penyebab"]}
    used_as_premise = set()
    rule_codes = set()

    for rule in kb["aturan"]:
        code = rule["kode"]
        if code in rule_codes:
            raise KnowledgeBaseError(f"{code}: kode aturan ganda")
        rule_codes.add(code)
        if rule["operator"] not in ("AND", "OR"):
            raise KnowledgeBaseError(f"{code}: operator harus AND atau OR")
        if not 0 < rule["cf"] <= 1:
            raise KnowledgeBaseError(f"{code}: CF aturan harus di antara 0 dan 1")
        unknown = set(rule["jika"]) - symptoms - intermediates
        if not rule["jika"] or unknown:
            raise KnowledgeBaseError(f"{code}: premis kosong atau tidak dikenal {unknown}")
        if rule["maka"] not in intermediates | causes:
            raise KnowledgeBaseError(f"{code}: kesimpulan tidak dikenal")
        # Fakta antara harus lengkap dihitung sebelum dipakai aturan lain.
        if rule["maka"] in used_as_premise:
            raise KnowledgeBaseError(f"{code}: {rule['maka']} sudah dipakai sebelum selesai")
        used_as_premise.update(set(rule["jika"]) & intermediates)

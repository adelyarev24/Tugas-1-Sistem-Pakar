"""Menjalankan skenario uji.  Perintah:  python tests/test_engine.py"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.inference_engine import InputError, diagnose  # noqa: E402
from engine.knowledge_base import load_knowledge_base  # noqa: E402


def run_case(kb, case):
    """Kembalikan (kode_penyebab_teratas, cf)."""
    try:
        results = diagnose(kb, case["input"])["hasil"]
    except InputError:
        return "ERROR", None
    return (results[0]["kode"], results[0]["cf"]) if results else (None, None)


def main():
    kb = load_knowledge_base()
    cases = json.loads((ROOT / "tests" / "test_cases.json").read_text(encoding="utf-8"))
    failed = 0
    for case in cases:
        code, cf = run_case(kb, case)
        ok = code == case["harapan"] and (
            cf is None if case["cf"] is None else cf is not None and abs(cf - case["cf"]) < 1e-6)
        failed += not ok
        shown = f"{code} {cf:.2%}" if cf is not None else str(code or "tidak ada penyebab")
        print(f"{case['id']} {'SESUAI' if ok else 'GAGAL '} {case['nama']}: {shown}")
    print(f"\n{len(cases) - failed}/{len(cases)} kasus sesuai")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()

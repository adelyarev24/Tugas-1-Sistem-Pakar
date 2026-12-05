"""Antarmuka terminal. Jalankan:  python app/cli.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from engine.inference_engine import InputError, diagnose, fact_name  # noqa: E402
from engine.knowledge_base import load_knowledge_base  # noqa: E402


def ask_level(levels):
    """Ulangi pertanyaan sampai pengguna memberi pilihan yang valid."""
    while True:
        choice = input("  Pilihan [0-4, Enter = 0]: ").strip() or "0"
        if choice in {str(i) for i in range(len(levels))}:
            return levels[int(choice)]["cf"]
        print("  Pilihan tidak valid, masukkan angka 0 sampai 4.")


def print_result(kb, result):
    print("\n=== PENELUSURAN FORWARD CHAINING ===")
    for step in result["jejak"]:
        premises = ", ".join(f"{c}={v:.2f}" for c, v in step["premis"].items())
        print(f"Iterasi {step['iterasi']} | {step['aturan']} ({step['operator']}: {premises})"
              f" -> {step['kesimpulan']} | {step['cf_premis']:.2f} x {step['cf_aturan']:.2f}"
              f" = {step['cf_hasil']:.3f} | CF sekarang {step['cf_sesudah']:.3f}")

    if result["fakta_antara"]:
        print("\nFakta antara:")
        for code, cf in result["fakta_antara"].items():
            print(f"  {code} {fact_name(kb, code)} (CF {cf:.2f})")

    print("\n=== HASIL DIAGNOSIS ===")
    if not result["hasil"]:
        print("Tidak ada aturan yang menghasilkan penyebab. Tambahkan gejala lain "
              "atau periksakan motor ke bengkel.")
        return
    for rank, item in enumerate(result["hasil"], 1):
        print(f"\n{rank}. {item['nama']}: {item['cf']:.1%} (aturan {', '.join(item['aturan_aktif'])})")
        print(f"   {item['deskripsi']}")
        for tip in item["solusi"]:
            print(f"   - {tip}")


def main():
    kb = load_knowledge_base()
    levels = kb["tingkat_keyakinan"]
    print("SISTEM PAKAR DIAGNOSIS MOTOR MATIC BOROS BENSIN")
    print("Hasil bersifat edukatif, bukan pengganti pemeriksaan mekanik.\n")
    print("Skala:", " | ".join(f"{i}={level['label']}" for i, level in enumerate(levels)))
    try:
        answers = {}
        for number, symptom in enumerate(kb["gejala"], 1):
            print(f"\n({number}/{len(kb['gejala'])}) {symptom['teks']}?")
            answers[symptom["kode"]] = ask_level(levels)
        print_result(kb, diagnose(kb, answers))
    except InputError as error:
        print(f"\n{error}")
    except (KeyboardInterrupt, EOFError):
        print("\nDibatalkan.")


if __name__ == "__main__":
    main()

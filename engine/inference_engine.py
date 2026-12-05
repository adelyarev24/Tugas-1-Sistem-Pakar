"""Mesin inferensi: Forward Chaining + Certainty Factor.

Alur:
1. Gejala yang dipilih pengguna dimasukkan ke memori kerja beserta CF-nya.
2. Setiap iterasi, aturan yang seluruh syaratnya terpenuhi dieksekusi.
3. Satu aturan hanya boleh dieksekusi satu kali.
4. Kesimpulan baru masuk ke memori kerja dan dapat memicu aturan lain.
5. Proses berhenti saat tidak ada lagi aturan yang bisa dieksekusi.
"""

# Premis dengan CF di bawah ambang ini dianggap tidak terpenuhi.
THRESHOLD = 0.2


class InputError(ValueError):
    """Masukan pengguna tidak valid."""


def combine_cf(old, new):
    """Gabungkan dua CF positif untuk hipotesis yang sama."""
    return old + new * (1 - old)


def parse_input(kb, answers):
    """Validasi jawaban {kode_gejala: cf}; kembalikan hanya yang terpenuhi."""
    if not isinstance(answers, dict):
        raise InputError("Format masukan harus berupa pasangan kode gejala dan nilai CF.")
    known = {item["kode"] for item in kb["gejala"]}
    allowed = {level["cf"] for level in kb["tingkat_keyakinan"]}
    facts = {}
    for code, value in answers.items():
        if code not in known:
            raise InputError(f"Kode gejala tidak dikenal: {code}")
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value not in allowed:
            raise InputError(f"Nilai keyakinan untuk {code} tidak valid: {value!r}")
        if value >= THRESHOLD:
            facts[code] = float(value)
    if not facts:
        raise InputError("Belum ada gejala yang dipilih. Pilih minimal satu gejala.")
    return facts


def evaluate_premise(rule, memory):
    """CF premis: AND memakai nilai minimum, OR memakai nilai maksimum.

    Mengembalikan None jika syarat aturan belum terpenuhi.
    """
    values = [memory[code] for code in rule["jika"] if code in memory]
    if rule["operator"] == "AND":
        return min(values) if len(values) == len(rule["jika"]) else None
    return max(values) if values else None


def diagnose(kb, answers):
    """Jalankan inferensi dan kembalikan hasil beserta jejak penalarannya."""
    facts = parse_input(kb, answers)
    memory = dict(facts)          # memori kerja
    pending = list(kb["aturan"])  # aturan yang belum dieksekusi
    trace = []
    iteration = 0

    while True:
        # Syarat diperiksa terhadap memori pada AWAL iterasi.
        snapshot = dict(memory)
        ready = [(rule, evaluate_premise(rule, snapshot)) for rule in pending]
        ready = [(rule, cf) for rule, cf in ready if cf is not None and cf >= THRESHOLD]
        if not ready:
            break
        iteration += 1
        for rule, premise_cf in ready:
            conclusion = rule["maka"]
            rule_result = premise_cf * rule["cf"]  # CF(H,E) = CF(E) x CF(aturan)
            before = memory.get(conclusion)
            after = rule_result if before is None else combine_cf(before, rule_result)
            memory[conclusion] = after
            pending.remove(rule)
            trace.append({
                "iterasi": iteration,
                "aturan": rule["kode"],
                "operator": rule["operator"],
                "premis": {c: snapshot[c] for c in rule["jika"] if c in snapshot},
                "cf_premis": premise_cf,
                "cf_aturan": rule["cf"],
                "cf_hasil": rule_result,
                "kesimpulan": conclusion,
                "cf_sebelum": before,
                "cf_sesudah": after,
                "alasan": rule["alasan"],
            })

    results = [
        {**cause,
         "cf": memory[cause["kode"]],
         "aturan_aktif": [t["aturan"] for t in trace if t["kesimpulan"] == cause["kode"]]}
        for cause in kb["penyebab"] if cause["kode"] in memory
    ]
    results.sort(key=lambda item: (-item["cf"], item["kode"]))

    return {
        "fakta_pengguna": facts,
        "fakta_antara": {c: memory[c] for c in kb["fakta_antara"] if c in memory},
        "hasil": results,
        "jejak": trace,
    }


def fact_name(kb, code):
    """Nama yang mudah dibaca untuk kode gejala, fakta antara, atau penyebab."""
    if code in kb["fakta_antara"]:
        return kb["fakta_antara"][code]
    for item in kb["gejala"] + kb["penyebab"]:
        if item["kode"] == code:
            return item.get("teks") or item["nama"]
    return code

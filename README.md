# DelCekMotors: Sistem Pakar Diagnosis Motor Matic Boros Bensin

Aplikasi sistem pakar untuk mencari penyebab konsumsi bensin yang boros pada **motor matic injeksi**. Pengguna memilih gejala beserta tingkat keyakinannya, lalu sistem menalar dengan **Forward Chaining** dan **Certainty Factor (CF)**, kemudian menampilkan penyebab, saran, dan alasannya.

> **Disclaimer:** hasil bersifat edukatif dan skrining awal, bukan pengganti pemeriksaan mekanik.

## 1. Identitas

| Keterangan | Isi |
|---|---|
| Nama | ADELYA REVALINA |
| NIM | 241011403324 |
| Mata kuliah | Kecerdasan Buatan |
| Domain | Diagnosis motor matic boros bensin |

## 2. Teknologi dan Cara Menjalankan

- Python 3.8 atau lebih baru
- Antarmuka web dengan HTML, CSS, dan JavaScript
- Tanpa library tambahan, tidak perlu `pip install`

Unduh repository ini (Code > Download ZIP), ekstrak, buka terminal di folder yang berisi `README.md`, lalu pilih salah satu:

```bash
python app/main.py            # versi web, buka http://127.0.0.1:8000
python app/cli.py             # versi terminal
python tests/test_engine.py   # menjalankan skenario uji
```

Jika perintah `python` tidak dikenali, gunakan `py` (Windows) atau `python3` (macOS/Linux). Jika port 8000 terpakai: `python app/main.py --port 8080`.

### Struktur proyek

```text
sistem pakar/
├── README.md
├── requirements.txt
├── knowledge_base/rules.json     # gejala, penyebab, aturan, sumber
├── engine/
│   ├── knowledge_base.py         # memuat dan memvalidasi basis pengetahuan
│   └── inference_engine.py       # Forward Chaining + CF
├── app/
│   ├── main.py                   # server web
│   ├── cli.py                    # antarmuka terminal
│   └── web/                      # index.html, style.css, app.js
└── tests/                        # test_cases.json, test_engine.py
```

Susunan ini mengikuti struktur sistem pakar pada modul Pertemuan 8: basis pengetahuan, mesin inferensi, memori kerja (*blackboard*, variabel `memory`), dan antarmuka pengguna. Akuisisi pengetahuan dilakukan dari artikel rujukan.

## 3. Basis Pengetahuan

### 3.1 Gejala (fakta masukan)

| Kode | Gejala | Kategori |
|---|---|---|
| G01 | Tarikan motor terasa berat | Terasa saat berkendara |
| G02 | Akselerasi atau respons gas menurun | Terasa saat berkendara |
| G03 | Mesin brebet atau tersendat saat digas | Mesin |
| G04 | Langsam (idle) tidak stabil | Mesin |
| G05 | Mesin sulit dihidupkan | Mesin |
| G06 | Mesin terasa kasar atau cepat panas | Mesin |
| G07 | Gredek saat motor mulai berjalan | CVT (penggerak) |
| G08 | Mesin meraung tetapi laju tidak sebanding | CVT (penggerak) |
| G09 | Ban terlihat kempis atau motor berat saat didorong | Ban |
| G10 | Tekanan angin ban jarang diperiksa | Ban |
| G11 | Filter udara lama tidak diganti | Riwayat perawatan |
| G12 | Busi lama tidak diperiksa atau diganti | Riwayat perawatan |
| G13 | CVT sudah lewat jadwal servis | Riwayat perawatan |
| G14 | Oli mesin sudah lewat jadwal ganti | Riwayat perawatan |
| G15 | Sering isi bensin eceran atau injektor tidak pernah dibersihkan | Riwayat perawatan |
| G16 | Sering melewati jalan berdebu | Kebiasaan dan lingkungan |
| G17 | Sering membuka gas atau mengerem secara mendadak | Kebiasaan dan lingkungan |
| G18 | Sering menarik gas sambil menahan rem | Kebiasaan dan lingkungan |
| G19 | Sering membawa beban berat | Kebiasaan dan lingkungan |

### 3.2 Fakta antara

| Kode | Fakta |
|---|---|
| F01 | Tenaga motor berkurang |
| F02 | Pembakaran terganggu |

### 3.3 Penyebab (kesimpulan)

| Kode | Penyebab | Saran utama |
|---|---|---|
| P01 | Tekanan angin ban kurang | Isi angin sesuai angka pada buku pedoman atau stiker motor. |
| P02 | Filter udara kotor | Periksa filter udara di bengkel. |
| P03 | Busi kotor atau aus | Periksa warna dan celah elektroda busi. |
| P04 | CVT kotor atau aus | Bersihkan dan periksa CVT di bengkel. |
| P05 | Injektor kotor | Bersihkan injektor dengan prosedur bengkel. |
| P06 | Oli mesin sudah tidak optimal | Ganti oli sesuai interval dan spesifikasi pabrikan. |
| P07 | Gaya berkendara dan beban boros | Buka gas secara bertahap dan jaga kecepatan stabil. |

### 3.4 Aturan IF-THEN

| Aturan | IF | THEN | CF aturan | Alasan |
|---|---|---|---|---|
| R01 | G01 OR G02 | F01 (Tenaga motor berkurang) | 1,0 | Tarikan berat atau respons lambat menandakan tenaga berkurang. |
| R02 | G03 OR G04 | F02 (Pembakaran terganggu) | 1,0 | Brebet atau langsam tidak stabil menandakan pembakaran terganggu. |
| R03 | G09 | P01 (Tekanan angin ban kurang) | 0,8 | Ban yang tampak kempis adalah tanda langsung kurang angin. |
| R04 | F01 AND G10 | P01 (Tekanan angin ban kurang) | 0,6 | Tenaga berkurang dan ban jarang dicek. |
| R05 | G11 | P02 (Filter udara kotor) | 0,6 | Filter yang lewat jadwal berpeluang tersumbat. |
| R06 | G11 AND G16 | P02 (Filter udara kotor) | 0,6 | Debu mempercepat filter menjadi kotor. |
| R07 | F01 AND G11 | P02 (Filter udara kotor) | 0,4 | Filter tersumbat dapat membuat tarikan berat. |
| R08 | G05 AND G12 | P03 (Busi kotor atau aus) | 0,8 | Sulit hidup pada busi yang lama tidak diperiksa. |
| R09 | F02 AND G12 | P03 (Busi kotor atau aus) | 0,7 | Busi lemah membuat mesin brebet atau idle tidak stabil. |
| R10 | G07 | P04 (CVT kotor atau aus) | 0,6 | Gredek umumnya berasal dari area kopling CVT. |
| R11 | G08 | P04 (CVT kotor atau aus) | 0,8 | Mesin meraung tanpa laju sebanding menandakan CVT selip. |
| R12 | F01 AND G13 | P04 (CVT kotor atau aus) | 0,7 | CVT yang tidak dirawat menurunkan penyaluran tenaga. |
| R13 | F02 AND G15 | P05 (Injektor kotor) | 0,7 | Kerak injektor mengganggu pembakaran. |
| R14 | F01 AND G15 | P05 (Injektor kotor) | 0,4 | Injektor kotor dapat menurunkan respons gas. |
| R15 | G14 | P06 (Oli mesin sudah tidak optimal) | 0,5 | Oli yang lewat jadwal menurun kemampuannya. |
| R16 | G06 AND G14 | P06 (Oli mesin sudah tidak optimal) | 0,7 | Mesin kasar atau panas dengan oli lama. |
| R17 | G17 OR G18 | P07 (Gaya berkendara dan beban boros) | 0,8 | Akselerasi agresif boros bahan bakar. |
| R18 | G19 | P07 (Gaya berkendara dan beban boros) | 0,5 | Beban berat menambah tenaga yang dibutuhkan. |

### 3.5 Skala keyakinan pengguna

| Pilihan | CF |
|---|---|
| Tidak | 0,0 |
| Mungkin | 0,4 |
| Kemungkinan besar | 0,6 |
| Hampir pasti | 0,8 |
| Pasti | 1,0 |

### 3.6 Sumber rujukan

1. [AstraOtoshop - Penyebab Bensin Motor Boros](https://astraotoshop.com/article/penyebab-bensin-motor-boros)
2. [Carmudi - Penyebab Motor Matik Boros Bensin](https://www.carmudi.co.id/journal/penyebab-motor-matik-boros-bensin-yang-sering-dianggap-remeh/)
3. [kumparanOTO - Jurus Agar Motor Matik Kamu Irit Bensin](https://kumparan.com/kumparanoto/jurus-agar-motor-matik-kamu-irit-bensin-1snG6VXeZXC)
4. [detikOto - Penyebab Gredek di Motor Matic](https://oto.detik.com/tips-and-tricks-motor/d-8619534/ternyata-ini-penyebab-gredek-di-motor-matic)
5. [AutoFun - 3 Komponen CVT yang Paling Sering Aus](https://www.autofun.co.id/berita-motor/3-komponen-cvt-motor-matic-yang-paling-sering-aus-dan-cara-merawatnya-473506)

Hubungan gejala dengan penyebab disusun dengan merujuk artikel di atas. Penyederhanaan menjadi aturan, **nilai CF, dan skala keyakinan merupakan estimasi pembuat**, bukan hasil wawancara atau validasi pakar.

## 4. Metode Inferensi

### 4.1 Forward Chaining

Penalaran maju dari fakta menuju kesimpulan:

1. Gejala yang dipilih masuk ke memori kerja.
2. Pada tiap iterasi, semua aturan yang syaratnya terpenuhi dieksekusi.
3. Setiap aturan hanya dieksekusi satu kali.
4. Fakta baru (misalnya F01) dapat memicu aturan pada iterasi berikutnya.
5. Proses berhenti jika tidak ada aturan lain yang bisa dieksekusi.

### 4.2 Certainty Factor

| Keperluan | Rumus |
|---|---|
| Premis AND | `CF(E) = min(CF(E1), CF(E2), ...)` |
| Premis OR | `CF(E) = max(CF(E1), CF(E2), ...)` |
| Hasil satu aturan | `CF(H,E) = CF(E) × CF(aturan)` |
| Gabungan aturan dengan kesimpulan sama | `CFgab = CF1 + CF2 × (1 − CF1)` |

Aplikasi hanya memakai CF positif (0 sampai 1). Premis dianggap terpenuhi jika CF-nya minimal 0,2. Aturan R01 dan R02 diberi CF 1,0 karena hanya mengelompokkan gejala menjadi fakta antara.

### 4.3 Contoh perhitungan (kasus TC02)

Masukan: G01 Tarikan berat = 0,8; G11 Filter udara lama tidak diganti = 1,0; G16 Sering lewat jalan berdebu = 0,8.

**Iterasi 1**

| Aturan | Perhitungan | Hasil | Memori kerja |
|---|---|---|---|
| R01: G01 OR G02 → F01 | max(0,8) × 1,0 | 0,8 | F01 = 0,8 |
| R05: G11 → P02 | 1,0 × 0,6 | 0,6 | P02 = 0,6 |
| R06: G11 AND G16 → P02 | min(1,0; 0,8) × 0,6 | 0,48 | P02 = 0,6 + 0,48 × (1 − 0,6) = 0,792 |

**Iterasi 2** (F01 baru tersedia)

| Aturan | Perhitungan | Hasil | Memori kerja |
|---|---|---|---|
| R07: F01 AND G11 → P02 | min(0,8; 1,0) × 0,4 | 0,32 | P02 = 0,792 + 0,32 × (1 − 0,792) = 0,85856 |

**Iterasi 3:** tidak ada aturan baru, proses berhenti.

**Kesimpulan:** filter udara kotor dengan CF **0,85856 (85,86%)**. Angka ini menyatakan tingkat keyakinan, bukan probabilitas statistik.

## 5. Fitur Penjelasan (Explanation Facility)

| Yang ditampilkan | Versi web | Versi terminal |
|---|---|---|
| Penyebab, nilai CF, dan saran | Kartu utama dan daftar kemungkinan lain | Bagian HASIL DIAGNOSIS |
| Fakta terpenuhi dan fakta antara | Bagian "Fakta di memori kerja" | Premis pada penelusuran dan daftar fakta antara |
| Aturan aktif, urutan iterasi, dan perhitungan CF | Tabel "Aturan yang aktif" | Bagian PENELUSURAN FORWARD CHAINING |
| Seluruh aturan dan sumber | Tab "Basis Pengetahuan" | Lihat `rules.json` |

Penanganan kondisi khusus:

- **Tidak ada gejala dipilih:** muncul pesan untuk memilih minimal satu gejala.
- **Nilai atau kode tidak valid:** ditolak dengan pesan kesalahan; versi terminal mengulang pertanyaan.
- **Tidak ada aturan penyebab yang cocok:** disarankan menambah gejala atau ke bengkel.
- **Nilai tertinggi sama:** versi web memberi tahu agar keduanya diperiksa.

## 6. Skenario Pengujian

| ID | Skenario | Input | Diharapkan | Keluaran aplikasi | Status |
|---|---|---|---|---|---|
| TC01 | Ban kempis | G09=1,0 | P01 80,00% | P01 80,00% | Sesuai |
| TC02 | Filter udara: tiga aturan digabung | G01=0,8, G11=1,0, G16=0,8 | P02 85,86% | P02 85,86% | Sesuai |
| TC03 | Busi: sulit hidup dan brebet | G03=0,8, G05=0,8, G12=1,0 | P03 84,16% | P03 84,16% | Sesuai |
| TC04 | CVT: gredek dan meraung | G07=0,8, G08=1,0 | P04 89,60% | P04 89,60% | Sesuai |
| TC05 | Injektor: idle tidak stabil | G04=1,0, G15=0,8 | P05 56,00% | P05 56,00% | Sesuai |
| TC06 | Oli: mesin kasar | G06=0,8, G14=1,0 | P06 78,00% | P06 78,00% | Sesuai |
| TC07 | Gaya berkendara dan beban | G17=0,8, G19=0,6 | P07 74,80% | P07 74,80% | Sesuai |
| TC08 | Gejala umum saja (tanpa penyebab) | G01=0,8 | Tidak ada penyebab | Tidak ada penyebab | Sesuai |
| TC09 | Input kosong | (kosong) | Pesan kesalahan | Pesan kesalahan | Sesuai |
| TC10 | Nilai keyakinan tidak valid | G01=5 | Pesan kesalahan | Pesan kesalahan | Sesuai |

Kolom hasil menunjukkan penyebab dengan CF tertinggi. Semua kasus dapat diulang dengan `python tests/test_engine.py`. Pengujian ini membuktikan program menghitung sesuai aturan, bukan akurasi diagnosis di lapangan.

## 7. Keterbatasan

- Hanya untuk motor matic injeksi, tidak mencakup karburator.
- Basis pengetahuan belum divalidasi mekanik.
- Hanya mencakup tujuh penyebab.

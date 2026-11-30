# Nama : Rajbi Muhammad Nizar, NIM = 251524027

# Cara Menjalankan Case 03: Pohon Tumbang

Panduan ini khusus untuk menjalankan skenario **Pohon Tumbang di Jl. Kembar, Selorejo** dengan titik:

- Start: Alfamart Olak Alen (simpul `0`)
- Goal: Sumberpucung (simpul `15`)
- File skenario: [case_03_pohon_tumbang.yaml](cases/scenarios/case_03_pohon_tumbang.yaml)

Skenario memuat dua perubahan dinamis:

1. Ruas Alfamart -> Melia ditutup, sehingga rute dialihkan melalui Jl. Nasional III.
2. Ruas Alfamart -> Melia dibuka kembali.

## 1. Persiapan

Buka terminal atau Command Prompt di folder root proyek, yaitu folder yang berisi `requirements.txt`.

Untuk Windows, buat dan aktifkan virtual environment:

```powershell
py -3.11 -m venv venv
venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m pip install matplotlib
```

Jika lingkungan Python sudah memiliki semua dependensi, langkah instalasi dapat dilewati.

## 2. Menjalankan Simulasi Case Pohon Tumbang

Jalankan Static Dijkstra:

```powershell
python -m scripts.run_simulation cases/scenarios/case_03_pohon_tumbang.yaml
```

Atau jalankan D* Lite:

```powershell
python -m scripts.run_simulation cases/scenarios/case_03_pohon_tumbang.yaml --algorithm dstar_lite
```

Untuk memaksa penggunaan Static Dijkstra:

```powershell
python -m scripts.run_simulation cases/scenarios/case_03_pohon_tumbang.yaml --algorithm pathfinding
```

Perintah dapat dijalankan selama terminal berada pada root proyek.

## 3. Alur yang Ditampilkan

Program akan menampilkan tiga tahap:

1. Rute awal: `[0, 7, 8, 9, 11, 13, 14, 15]` dengan biaya `15.0`.
2. Saat pohon tumbang: `[0, 3, 4, 5, 6, 11, 13, 14, 15]` dengan biaya `22.0`.
3. Setelah pohon dievakuasi: rute kembali menjadi `[0, 7, 8, 9, 11, 13, 14, 15]` dengan biaya `15.0`.

Setiap tahap juga membuka gambar graf Matplotlib. Tutup satu jendela gambar untuk melanjutkan ke tahap berikutnya.

## 4. Hasil dan Log

Hasil kuantitatif otomatis disimpan ke:

```text
output/output_case_03_pohon_tumbang.json
```

File JSON berisi jejak eksekusi algoritma, perubahan rute, dan biaya pada setiap tahap.

## 5. Menjalankan Benchmark Case 03

Benchmark Static Dijkstra:

```powershell
python -m scripts.run_benchmark cases/scenarios/case_03_pohon_tumbang.yaml
```

Benchmark D* Lite:

```powershell
python -m scripts.run_benchmark cases/scenarios/case_03_pohon_tumbang.yaml --algorithm dstar_lite
```

## 6. Pengujian

Menjalankan pengujian seluruh proyek:

```powershell
python -m pytest
```

Menjalankan pengujian khusus loader dan Dijkstra:

```powershell
python -m pytest -v tests/test_scenario_loader.py tests/test_dijkstra.py tests/test_dstar_lite.py
```

## 7. Struktur Relevan

- Skenario dan event: [case_03_pohon_tumbang.yaml](cases/scenarios/case_03_pohon_tumbang.yaml)
- Entry point simulasi: [scripts/run_simulation.py](scripts/run_simulation.py)
- Loader YAML: [cases/scenario_loader.py](cases/scenario_loader.py)
- Implementasi Static Dijkstra: [algorithms/pathfinding/static_dijkstra.py](algorithms/pathfinding/static_dijkstra.py)
- Implementasi D* Lite: [algorithms/pathfinding/dstar_lite.py](algorithms/pathfinding/dstar_lite.py)
- Hasil JSON: [output/output_case_03_pohon_tumbang.json](output/output_case_03_pohon_tumbang.json)

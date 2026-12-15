# Praktikum NGINX, Docker, dan k6 — DRAFT

Project untuk Steven Romallo (NIM 101012330128). Dua PDF acuan belum tersedia. Lab ID SR-128 dipilih sendiri atas instruksi pengguna; penggunaannya dan implementasi harus dicocokkan dengan ketentuan dosen.

## Status

- Docker Desktop 4.91.0 / Engine 29.8.0 dan Compose tersedia; pada sesi Codex ini akses daemon memerlukan proses di luar sandbox.
- k6 2.4.0 portable tersedia di `tools/k6`; skrip benchmark dan demo menambahkan lokasinya ke PATH proses.
- Routing 1, 2, dan 6 replica terverifikasi. Demo alternatif pada port 18129 selesai 6/6. Benchmark individual SR-128 selesai 9/9 dan challenge 6/6; kesesuaian dengan modul belum diverifikasi.
- Hasil k6, monitoring, grafik, dan laporan SR-128 tersedia. Median resource spike belum dihitung karena spike_3 memiliki sampel tidak lengkap; laporan masih draft.

## Menjalankan ulang untuk demonstrasi

Dalam PowerShell pada folder project, setelah Docker Desktop berjalan:

```powershell
docker compose up -d --build --scale backend=2
docker compose restart loadbalancer
docker compose ps
curl.exe -fsS http://127.0.0.1:8128/
curl.exe -fsS http://127.0.0.1:8128/health
curl.exe -fsS http://127.0.0.1:8128/work
powershell -ExecutionPolicy Bypass -File scripts/verify_routing.ps1 -Expected 2
```

`.env` memakai `LAB_ID=SR-128`, dipilih sendiri oleh pengguna. Jika dosen menentukan ID lain, ubah nilainya dan jalankan `docker compose up -d --scale backend=2` untuk menerapkan environment; evaluasi kembali hasil yang harus diulang. Scaling ke enam replica dan verifikasi:

```powershell
docker compose up -d --scale backend=6
docker compose restart loadbalancer
powershell -ExecutionPolicy Bypass -File scripts/verify_routing.ps1 -Expected 6
```

Setelah bukti selesai, hentikan hanya project ini dengan `docker compose down`. Port 8080 pernah digunakan Jenkins; jangan hentikan container lain untuk membebaskannya.

## Eksperimen dan analisis

- `scripts/check_environment.ps1`: catat pemeriksaan environment.
- `scripts/run_demo.ps1 -Port 18129`: demo lengkap pada project dan port alternatif; enam hasil yang sudah ada dilewati. Hasil tersimpan di `results/demo_alternative/`, bukan demo port 8080.
- `scripts/run_benchmark.ps1` dan `scripts/run_benchmark.ps1 -Challenge`: membutuhkan Lab ID non-placeholder di `.env`; benchmark 1/2/6 replica dan challenge enam replica masing-masing tiga run. Skrip menangani exit 99 threshold jika ringkasan valid, serta tidak menimpa hasil yang sudah ada. Periksa provenance sebelum memakai hasil lama.
- `scripts/run_benchmark.ps1 -Validation`: uji singkat terpisah; mode tambahan `-ValidationMode repeats`, `threshold`, dan `profile` untuk validasi. Data ada di `results/validation/`, bukan hasil final.
- `scripts/validate_challenge.ps1`: satu run steady dan spike dengan placeholder pada port 18131; data tersimpan terpisah. Skrip berhenti bila output telah ada.
- `python scripts/summarize_resources.py --challenge-validation --require-complete`, lalu `python scripts/plot_challenge_resources.py`: ringkasan dan grafik resource validasi. CPU merupakan jumlah persentase container; dapat melebihi 100%. Sampel tidak mencakup k6 dan tidak disejajarkan tepat dengan tahap VU.
- `python scripts/summarize_resources.py --require-complete`: periksa data resource 15 run final dan hasilkan quality, summary, timeseries, serta median. `python scripts/analyze_results.py` memproses hasil k6 aktual. Matplotlib project di `tools/python-deps` ditujukan untuk Python 3.12.
- `scripts/run_all.ps1` menggunakan demo port 8080 secara default; karena port tersebut pernah terpakai, jalankan komponen terpisah dengan port alternatif atau setelah memastikan port 8080 tersedia. Jangan menjalankan benchmark secara paralel.

Mode validasi berhasil diuji pada Docker/k6 aktual, termasuk pengulangan singkat, resume dengan hash, threshold gagal, dan satu run 70 detik dengan placeholder. Belum ada rangkaian final penuh yang diuji. Periksa `documentation/execution_checkpoint.json` sebelum melanjutkan.

## Dokumen dan bukti

- `documentation/video_script.md`: naskah video draft dengan penanda bagian yang harus diganti setelah hasil final.
- `documentation/submission_checklist.md`: status dan perbedaan ketentuan yang belum diverifikasi dari PDF.
- `documentation/environment_check.txt`, `troubleshooting.md`, dan `execution_checkpoint.json`: environment, riwayat masalah, dan status.
- `report/Laporan_DRAFT_101012330128.pdf` dan `.docx`: draft; PDF dibuat terpisah dari DOCX dan halaman bisa berbeda.
- `results/`, `graphs/`: hasil asli dan grafik yang diberi label sesuai asalnya. Belum ada video rekaman, tautan video, atau pengumpulan Moodle.

## Pembaruan 15 Desember 2026 — SR-128
Pengguna memilih Lab ID SR-128. Benchmark 9/9 dan challenge 6/6 telah dijalankan di localhost; kesesuaian ID dan implementasi dengan PDF dosen masih belum diverifikasi. Analisis k6 ada di results/processed dan laporan baru report/Laporan_SR128_DRAFT.pdf/.docx. Resource spike_3 memuat satu sampel tidak lengkap; spike_2 hanya tujuh sampel sehingga median resource spike tidak disajikan. Naskah video aktual: documentation/video_script_SR128.md. Project praktikum dihentikan setelah pengujian.

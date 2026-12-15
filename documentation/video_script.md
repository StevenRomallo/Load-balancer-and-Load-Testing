# Naskah video demonstrasi — draft 4 menit 50 detik

Status: naskah persiapan, belum direkam. Angka yang tersedia berasal dari demo alternatif atau validasi, bukan benchmark/challenge individual final. Sebelum merekam untuk pengumpulan, masukkan Lab ID dosen, cocokkan implementasi dengan kedua PDF, selesaikan eksperimen final, lalu ganti bagian hasil dengan angka final. Jangan menyebut Lab ID placeholder sebagai nilai dosen.

## Persiapan sebelum rekam

- Buka terminal PowerShell pada folder project dan mulai Docker Desktop. Pastikan port 8128 tersedia.
- Untuk demonstrasi sementara: `.env` masih berisi `LAB_ID=PENDING_LAB_ID`. Setelah dosen memberi Lab ID, ganti nilainya dan jalankan ulang container agar environment terbaru diterapkan.
- Jalankan `docker compose up -d --build --scale backend=2` kemudian `docker compose restart loadbalancer`. Siapkan `README.md`, `nginx/nginx.conf`, `results/demo_alternative/summary.csv`, dan grafik pada folder `graphs`.
- Hasil demo yang sudah tersimpan dapat diperlihatkan tanpa menjalankan ulang benchmark. Jangan arahkan k6 ke luar localhost. Akhiri demonstrasi dengan `docker compose down` pada folder project.

## 00:00–00:20 — Perkenalan

**Narasi:** “Halo, saya Steven Romallo, NIM 101012330128. Saya akan menunjukkan implementasi NGINX load balancing dengan Flask, Docker Compose, dan pengujian menggunakan Grafana k6. Rekaman ini adalah draft demonstrasi; hasil individual final masih menunggu Lab ID dan referensi praktikum.”

**Tampilkan:** sampul `report/Laporan_DRAFT_101012330128.pdf`. **Bukti/perintah:** tidak ada. **Grafik:** belum ada.

## 00:20–00:50 — Arsitektur

**Narasi:** “Permintaan menuju alamat lokal port 8128 diterima oleh NGINX. NGINX meneruskan permintaan ke backend Flask melalui jaringan Docker. Backend memakai Gunicorn satu worker dan dapat diperbanyak dengan Docker Compose. NGINX menggunakan round robin.”

**Tampilkan:** `compose.yaml` dan `nginx/nginx.conf`. **Perintah:** `docker compose ps`. **Bukti:** daftar container dan port 127.0.0.1:8128. **Grafik:** belum ada.

## 00:50–01:20 — Konfigurasi NIM

**Narasi:** “Tiga digit terakhir NIM adalah 128, dua digit terakhir 28, dan digit terakhir 8. Dari konfigurasi individual, saya memperoleh port 8128, 162800 iterasi, dua replica awal, enam replica setelah scaling, dan maksimum 58 virtual user.”

**Tampilkan:** `.env` dan tabel konfigurasi pada laporan draft. **Perintah:** `Get-Content .env`. **Bukti:** nilai konfigurasi; jelaskan jika Lab ID masih placeholder. **Grafik:** belum ada.

## 01:20–01:50 — API dan Lab ID

**Narasi:** “Endpoint utama menunjukkan Lab ID yang dikonfigurasi dan identitas container. Endpoint health memeriksa layanan, sedangkan endpoint work menjalankan komputasi dan mengembalikan jumlah iterasi serta waktu komputasinya. Pada rekaman draft ini, Lab ID yang terlihat masih placeholder.”

**Tampilkan/perintah:** `curl.exe -fsS http://127.0.0.1:8128/`; `curl.exe -fsS http://127.0.0.1:8128/health`; `curl.exe -fsS http://127.0.0.1:8128/work`. **Bukti:** respons aktual dan iterasi 162800. **Grafik:** belum ada.

## 01:50–02:30 — Routing dan scaling

**Narasi:** “Saya memeriksa distribusi request dari ID container yang menjawab. Dengan dua replica, dua ID seharusnya terlihat. Saya menambah jumlah replica menjadi enam dan me-restart NGINX agar resolusi upstream diperbarui; setelah itu enam ID seharusnya terlihat.”

**Tampilkan/perintah:** `powershell -ExecutionPolicy Bypass -File scripts/verify_routing.ps1 -Expected 2`; `docker compose up -d --scale backend=6`; `docker compose restart loadbalancer`; `powershell -ExecutionPolicy Bypass -File scripts/verify_routing.ps1 -Expected 6`. **Bukti:** ID unik aktual, bukan sekadar daftar container. **Grafik:** belum ada.

## 02:30–03:30 — Hasil demo alternatif

**Narasi:** “Benchmark individual final belum tersedia. Sebagai demonstrasi sementara, saya menampilkan enam run demo pada port 18129, dengan maksimum 50 virtual user dan 150000 iterasi. Median throughput adalah 167,94 request per detik pada satu replica dan 516,43 pada empat replica. Median P95 masing-masing 308,07 dan 353,02 milidetik. Failed requests nol persen pada semua run. Lima dari enam run melampaui threshold P95 300 milidetik. Ini adalah hasil demo, sehingga tidak boleh disajikan sebagai benchmark individual.”

**Tampilkan:** `results/demo_alternative/summary.csv` dan `graphs/demo_alternatif.png`. **Perintah:** `Get-Content results/demo_alternative/summary.csv`. **Bukti:** enam baris dan nilai median. **Grafik:** jelaskan kedua panel throughput dan P95; lebih tinggi tidak selalu berarti lebih baik untuk latency.

## 03:30–04:20 — Challenge steady dan spike

**Narasi:** “Digit terakhir NIM saya adalah delapan, sehingga rancangan challenge membandingkan steady dan spike. Saya sudah menguji masing-masing profil sekali dengan enam replica dan Lab ID validasi. Pada uji sementara, steady menghasilkan sekitar 605,70 request per detik dengan P95 300,34 milidetik; spike sekitar 567,18 dengan P95 212,17 milidetik. Keduanya tidak memiliki failed requests. Satu run per profil belum cukup untuk menarik kesimpulan; challenge final memerlukan tiga pengulangan per profil.”

**Tampilkan:** `tests/steady_test.js`, `tests/spike_test.js`, dan `results/validation/challenge_load/steady.json` serta `spike.json`. **Perintah:** `Get-Content results/validation/challenge_resource_analysis/resource_summary.csv`. **Bukti:** ringkasan resource dan file JSON. **Grafik:** `graphs/challenge_validation_resources.png`; jelaskan jumlah CPU seluruh container dapat melebihi 100%, dan sampel tidak mencakup k6.

## 04:20–04:50 — Analisis dan penutup

**Narasi:** “Demo menunjukkan throughput lebih tinggi pada empat replica, tetapi P95 median juga lebih tinggi. Data demo belum cukup menjelaskan penyebabnya. Beberapa container pada satu host masih memiliki satu titik kegagalan host, dan scaling manual berbeda dari autoscaling. Setelah referensi dan Lab ID diterima, benchmark individual dan challenge final akan diselesaikan sebelum laporan dikumpulkan.”

**Tampilkan:** bagian kesimpulan draft dan checklist. **Perintah:** `docker compose down` setelah selesai merekam. **Bukti:** `docker compose ps` setelah penghentian. **Grafik:** tunjukkan kembali median demo jika diperlukan.

**Catatan durasi:** 4:50 adalah target; baca dengan tempo alami dan potong jeda terminal saat mengedit. Belum ada video atau tautan video.

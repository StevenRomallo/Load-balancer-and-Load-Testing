from pathlib import Path
import csv
root=Path(__file__).resolve().parent.parent
def read(name):
 with (root/'results/processed'/name).open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
b=read('benchmark_median.csv');c=read('challenge_median.csv')
if len(b)!=3 or len(c)!=2: raise ValueError('Incomplete data')
def n(x):return f"{float(x):.2f}"
text=f"""# Naskah video demonstrasi — SR-128 (target 4 menit 50 detik)

Status: draft berdasarkan hasil aktual. SR-128 dipilih sendiri; belum dikonfirmasi terhadap PDF atau dosen. Video belum direkam. Periksa kembali ketentuan sebelum pengumpulan.

## Persiapan

Buka PowerShell di folder project, jalankan Docker Desktop, lalu `docker compose up -d --build --scale backend=2` dan `docker compose restart loadbalancer`. Siapkan laporan draft, `results/processed/benchmark_all_runs.csv`, `benchmark_median.csv`, `challenge_median.csv`, dan grafik. Setelah demonstrasi, `docker compose down`.

## 00:00–00:20 — Perkenalan

Narasi: “Halo, saya Steven Romallo, NIM 101012330128. Saya akan menjelaskan implementasi NGINX load balancing, Docker horizontal scaling, dan pengujian dengan k6. Lab ID SR-128 saya pilih sendiri dan kesesuaiannya dengan aturan dosen masih perlu dikonfirmasi.”

Tampilkan sampul laporan. Bukti/perintah/grafik: tidak ada.

## 00:20–00:50 — Arsitektur

Narasi: “Klien lokal mengakses NGINX di port 8128. NGINX meneruskan permintaan ke backend Flask melalui Docker bridge. Gunicorn menggunakan satu worker dan satu thread; jumlah container dapat diubah melalui Compose.”

Tampilkan `compose.yaml` dan `nginx/nginx.conf`; jalankan `docker compose ps` sebagai bukti gateway dan backend.

## 00:50–01:20 — Konfigurasi

Narasi: “NIM menghasilkan X 128, Y 28, dan Z 8. Pengujian menggunakan 162800 iterasi, maksimum 58 virtual user, serta skenario satu, dua, dan enam replica.”

Tampilkan `.env`; jalankan `Get-Content .env`. Bukti: nilai SR-128 dan konfigurasi.

## 01:20–01:50 — Verifikasi API

Narasi: “Endpoint utama menunjukkan Lab ID dan container yang menjawab. Health menunjukkan kondisi layanan, dan work menjalankan komputasi serta mengembalikan iterasi.”

Jalankan `curl.exe -fsS http://127.0.0.1:8128/`, lalu `/health` dan `/work`. Tampilkan respons aktual.

## 01:50–02:30 — Scaling

Narasi: “Saya memeriksa distribusi lewat ID yang menjawab, lalu menaikkan replica menjadi enam dan me-restart NGINX. Enam ID unik menunjukkan bahwa seluruh replica menerima request.”

Jalankan `powershell -ExecutionPolicy Bypass -File scripts/verify_routing.ps1 -Expected 2`, `docker compose up -d --scale backend=6`, `docker compose restart loadbalancer`, lalu `powershell -ExecutionPolicy Bypass -File scripts/verify_routing.ps1 -Expected 6`. Tampilkan ID aktual.

## 02:30–03:30 — Benchmark

Narasi: “Tiap skenario diuji tiga kali. Median throughput untuk satu, dua, dan enam replica berturut-turut adalah {n(b[0]['throughput'])}, {n(b[1]['throughput'])}, dan {n(b[2]['throughput'])} request per detik. Median P95 berturut-turut adalah {n(b[0]['p95_ms'])}, {n(b[1]['p95_ms'])}, dan {n(b[2]['p95_ms'])} milidetik. Threshold P95 diperiksa pada setiap run; kegagalan threshold tetap dilaporkan.”

Tampilkan `benchmark_all_runs.csv` dan `benchmark_median.csv`; jelaskan `graphs/throughput.png` dan `graphs/p95_ms.png`.

## 03:30–04:20 — Challenge

Narasi: “Untuk digit terakhir NIM delapan, saya membandingkan steady dan spike dengan enam replica. Median throughput steady adalah {n(c[0]['throughput'])} dan spike {n(c[1]['throughput'])} request per detik. Median P95 steady {n(c[0]['p95_ms'])} dan spike {n(c[1]['p95_ms'])} milidetik. Keduanya diuji tiga kali.”

Tampilkan `challenge_median.csv`, `resource_medians.csv`, dan `graphs/challenge.png`; jelaskan angka resource merupakan total container, bukan penggunaan seluruh host; median resource spike belum tersedia karena satu sampel tidak lengkap.

## 04:20–04:50 — Penutup

Narasi: “Hasil menunjukkan perubahan throughput dan latency ketika jumlah replica dan pola beban berubah. Container pada satu host masih memiliki satu titik kegagalan, dan scaling manual berbeda dari autoscaling. Host ini juga menjalankan container lain selama pengujian. Kesesuaian ID dan implementasi dengan instruksi dosen masih perlu diverifikasi.”

Tampilkan kesimpulan laporan. Jalankan `docker compose down` setelah selesai; cek `docker compose ps`. Jangan menyebut video telah diunggah sebelum benar-benar dilakukan.
"""
(root/'documentation/video_script_SR128.md').write_text(text,encoding='utf-8')

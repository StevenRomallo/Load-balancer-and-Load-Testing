# Status
Docker CLI dan Compose tersedia; daemon awalnya tidak terhubung. Docker Desktop dicoba dijalankan. k6 tidak ditemukan dan winget tidak dapat diakses dari sesi ini. PDF dan Lab ID masih diperlukan.

## Pemeriksaan lanjutan
`docker desktop status` tidak dapat mengambil status; `docker desktop start` gagal karena registry Docker Desktop tidak ditemukan. Docker API mengembalikan permission denied dan WSL mengembalikan Wsl/E_ACCESSDENIED dalam sesi ini. Penyebab sistem belum dipastikan. Unduhan resmi GitHub gagal karena resolusi DNS di terminal. Tidak ada perubahan registry atau konfigurasi sistem yang dilakukan.

## Pemeriksaan terbaru
Docker Desktop 4.91 dan Engine 29.8 berfungsi di luar sandbox; penolakan sebelumnya berasal dari akses sesi. k6 2.4.0 portable di tools/k6, SHA-256 ZIP diverifikasi terhadap metadata rilis Grafana. Smoke test localhost 3 detik dengan PENDING_LAB_ID lulus; bukan benchmark final. Routing 1, 2, 6 replica terverifikasi. Port 8080 dipakai jenkins-server; demo ditunda. Container praktikum dihentikan.

## Validasi demo dan otomasi
Demo alternatif port 18129 selesai 6/6, dengan placeholder dan beban demo; enam hasil terpisah dari benchmark final. Threshold P95 gagal pada beberapa run; data tetap disimpan. Validasi satu skenario awalnya gagal karena bentuk array PowerShell, diperbaiki sebelum pengulangan. Tiga pengulangan singkat dan resume terverifikasi (hash identik), threshold paksa menghasilkan exit 99 dan disimpan, satu profil lengkap 58 VU diuji dengan Lab ID validasi. Kedua skrip challenge kemudian diuji di bawah beban masing-masing sekali dengan Lab ID validasi; pengulangan final masih tertunda.

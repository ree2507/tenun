# Status — Tenun Mockup 3D

## Sesi 1 — 2026-12-13

**Dikerjakan**
- Interview grill-me: Q1–Q10 terjawab; keputusan ada di `context/PRD.md` §6.
- Generator model `scripts/build_glb.py` (Python + Pillow, tanpa Blender):
  lathe elips untuk badan/rok/kerah/waistband, tube untuk lengan, elipsoid untuk kepala,
  tangan, kaki. Lengan dibangun satu kali lalu dicerminkan agar simetris.
- `outfit.glb` 202 KB, 17 primitive, ±6.600 segitiga; tekstur 128×416 posterize 16 warna,
  repeat 4× keliling, sampler NEAREST.
- `index.html`: model-viewer 4.0.0, tombol Depan/Belakang/Detail motif, QR, pill status,
  panel arsitektur, sinkronisasi kamera MQTT (throttle 120 ms, kirim hanya saat berubah,
  redam pantulan 420 ms), presence heartbeat 4 s.
- Deploy GitHub Pages `ree2507/tenun` → https://ree2507.github.io/tenun/ (HTTPS, GLB & QR 200).

**Temuan**
- `masterJPG2.jpg` memang seamless horizontal (selisih kolom kiri/kanan 0,2/255) → aman
  di-repeat; palet dominan navy `#222035` (42%).
- Broker `broker.emqx.io:8084` (WSS) reachable; `test.mosquitto.org:8081` timeout.
- Proporsi rok awal terlalu lebar: w/h 0,66 vs 0,397 di mockup → dikecilkan.
- Kebocoran sync: 51 pesan/9 s saat kamera diam → diperbaiki dengan diff state.
- Artefak "srigala di siku" ternyata sambungan tube lama; diganti lengan cermin.

**Diverifikasi**
- Halaman live 200, GLB 200 (202 KB), QR 200; `mv.loaded` true di 1400×900 dan 390×844.
- Presence 2 tab: "live · 2 perangkat"; state kamera dari klien luar diterapkan (12° → 52°).
- Model bottom 732 px < bar bawah 768 px (tidak tertutup).

**Koreksi framing**
- `min/max-camera-orbit` dengan `auto` pada radius meng-clamp radius ke nilai auto,
  sehingga figur terpotong di kepala. Diganti radius eksplisit (`1m`..`8m`) + radius
  kamera 3,9 m; margin atas/bawah desktop 122/137 px, mobile 42/135 px.

**Belum bisa diverifikasi**
- AR kamera di HP Android (butuh perangkat fisik; `canActivateAR` false di desktop).
- iOS/Quick Look (belum ada `.usdz`).

**Terbuka**
- Klausa "Unity atau Unreal Engine" di CPMK 03 mata kuliah AR/VR — perlu konfirmasi dosen.

## Sesi 2 — 2026-12-13 (revisi)

**Dikerjakan**
- Revisi dari Rey: panel "Sistem terdistribusi" dan pill status dihapus; QR diganti
  `newBarcode.png` (hasil kompres 520 px, 10 KB); judul jadi "Desain Motif Tenun Digital
  Batu Karampuana" + alamat desa; tombol "Detail motif" dihapus.
- Bagian baru: Makna setiap elemen (5 motif + swatch hasil potong pola asli), Spesifikasi
  (60 × 180 cm, ATBM, katun/polyester, warna, penggunaan), Desain statis (pola datar +
  garis ukur 60 cm / 180 cm).
- Halaman jadi scrollable: stage 68vh, `interaction-policy="allow-when-visible-and-focused"`.

**Temuan**
- `newBarcode.png` bukan QR halaman ini melainkan kreasi Assemblr (`asblr.com/s3a0Gz4`) —
  sudah dicek redirect-nya, jadi tautan QR di halaman mengarah ke sana.
- Teks slide sulit dibaca OCR: satu kata pada makna BORDER terbaca "ketetapan" (variasi
  bacaan: ketatuan/ketataan/ketaatan). Perlu dikonfirmasi Rey.
- Garis ukur sempat melebar sepanjang figure; diperbaiki dengan wrapper `.frame`.

**Diverifikasi**
- Garis ukur 124 px (lebar gambar) dan 400 px (tinggi gambar) — presisi.
- Roda mouse: menggulir halaman di header/model/bawah; setelah klik viewer, roda men-zoom.
- Mobile 390×844: tombol AR 569..612, bar 623..664 (tidak tabrakan), QR disembunyikan,
  tidak ada overflow horizontal.

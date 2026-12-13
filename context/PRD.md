# PRD — Tenun Mockup 3D

- Status: deployed (v2 — revisi Rey), menunggu konfirmasi dosen soal klausa Unity/Unreal
- Tanggal: 2026-12-13
- Referensi: https://ree2507.github.io/tenun/

## 1. Tujuan

Mockup 3D interaktif dari desain "kemeja mandarin + rok tenun" yang sudah ada sebagai
gambar 2D (`mockup1.png`) dan pola tenun (`masterJPG2.jpg`). Dikerjakan tanpa Blender:
geometri parametrik → GLB → ditampilkan lewat `<model-viewer>` sehingga bisa diputar,
di-zoom, dan dibuka dalam mode AR kamera lewat QR di HP Android.
Berhasil = satu link publik yang langsung menampilkan model bisa diputar/zoom di laptop,
dan QR di HP membuka model + tombol AR, dengan dua perangkat bisa tampil sinkron.

## 2. Audiens / pengguna

Rey (mahasiswa) sebagai presenter; dosen penguji CPMK sebagai penonton; kelas yang
memindai QR dari layar proyektor.

## 3. Scope v1

| Bagian | Isi |
|---|---|
| `/` (index.html) | Viewer 3D (tombol Depan/Belakang), QR pojok kanan bawah, bagian Makna setiap elemen, Spesifikasi, Desain statis |
| `outfit.glb` | Mannequin stylized + kemeja mandarin + rok tenun bertekstur (17 primitive, ±6.600 segitiga) |
| `assets/*.png` | Swatch motif (border, zigzag, matahari, batu, ombak) dipotong dari pola asli |

## 4. Stack & teknis

- Statis: `index.html` + `outfit.glb` + `textile.png` + `qr.png`, hosting GitHub Pages
  (`ree2507/tenun`, branch `main`).
- `<model-viewer>` 4.0.0 dan `mqtt.js` 5.10.1 dari unpkg (dipin versinya).
- Broker MQTT publik `wss://broker.emqx.io:8084/mqtt`, room `tenun-f0925-2026-7f3a`.
- Model dibangun Python murni (`scripts/build_glb.py`) + Pillow; tanpa Blender/three.js.
  Ukuran meter, Y ke atas, tinggi figur 1,74 m.

## 5. Konten

Asli, bukan dummy: `masterJPG2.jpg` (128×416, seamless horizontal) diposterize 16 warna
→ `textile.png`, di-repeat 4× keliling rok, sampler NEAREST agar blok pixel tetap tajam.
Tidak ada data palsu di halaman.

## 6. Keputusan terkunci

| # | Keputusan |
|---|---|
| 1 | Full outfit (kemeja + rok), satu mannequin; rotasi menggantikan mannequin belakang di mockup |
| 2 | Geometri prosedural (lathe elips + tube), bukan aset GLB dari internet |
| 3 | Interaksi: drag = orbit, scroll/pinch = zoom, tombol preset 3 sudut; tanpa scroll-narrative |
| 4 | WebAR (`model-viewer` + Scene Viewer Android), bukan Unity/Unreal; QR menuju halaman yang sama |
| 5 | Hosting GitHub Pages (repo publik) + broker MQTT publik — link tetap hidup tanpa laptop |
| 6 | Sinkronisasi: state kamera ≤10 Hz, hanya saat berubah; presence heartbeat 4 s |
| 7 | Revisi: panel "Sistem terdistribusi" dan pill status dihapus dari tampilan (sync tetap jalan) |
| 8 | Revisi: QR diganti `newBarcode.png` → kreasi AR Assemblr (`asblr.com/s3a0Gz4`), bukan halaman ini |
| 9 | Revisi: judul jadi "Desain Motif Tenun Digital Batu Karampuana" + alamat Desa Towale; tombol Detail motif dihapus |
| 10 | Konten baru (makna, spesifikasi, desain statis) memakai font & warna tema situs, bukan palet slide |

## 7. Eksplisit DI LUAR scope v1

- Tanpa Unity/Unreal (klausa CPMK 03 — lihat Open items).
- Tanpa iOS/USDZ: iPhone belum diuji; tombol AR butuh `.usdz` untuk Quick Look.
- Tanpa cloth simulation, animasi, atau variasi warna kain.
- Tanpa panel penjelasan arsitektur di UI (dihapus pada revisi; arsitektur tetap ada di README).
- Tanpa backend sendiri (tidak ada server Node yang di-deploy); "cloud" = broker publik.
- Tanpa laporan/dokumentasi terpisah — laporan sudah dibuat Rey di luar repo ini.

## 8. Rencana verifikasi

- `https://ree2507.github.io/tenun/` → 200; `outfit.glb` → 200 (202 KB); `qr.png` → 200.
- `mv.loaded === true` di desktop dan viewport 390×844; tidak ada overflow horizontal.
- Garis ukur desain statis menempel di tepi gambar (terukur: garis 124 px = lebar gambar,
  400 px = tinggi gambar).
- Roda mouse di area viewer menggulir halaman; setelah viewer diklik, roda men-zoom kamera.
- QR hasil kompres `newBarcode.png` ter-dekode ke `https://asblr.com/s3a0Gz4`.
- Kirim state kamera dari klien luar (Node MQTT) → tab ikut berubah (12° → 52° teramati).
- Belum terverifikasi: AR di HP Android (butuh perangkat fisik) dan Safari iOS.

## 9. Open items

- **Klausa "Unity atau Unreal Engine" di CPMK 03** — proyek ini WebAR. Perlu konfirmasi
  dosen; kalau ditolak, kerja ulang besar (Unity + build WebGL) tidak mungkin dalam 1 hari.
- APK/USDZ untuk iPhone belum ada.
- Nama room MQTT masih hardcoded; kalau dua kelas memakai link yang sama, mereka akan
  saling sinkron.

## 10. Catatan pengembangan

- `shortcut: sambungan lengan memakai tube yang menembus badan, bukan topologi jahitan —
  upgrade kalau model perlu didekatkan sampai terlihat jahitan bahu.`
- `shortcut: tekstur 128×416 di-repeat apa adanya; pola dianggap seamless karena kolom
  kiri/kanan memang identik (beda rata-rata 0,2/255).`
- Rotasi otomatis tidak dipakai supaya tidak bertabrakan dengan sinkronisasi kamera.

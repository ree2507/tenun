# Desain Motif Tenun Digital Batu Karampuana — Desa Towale

Mockup 3D kemeja mandarin + rok tenun, dibangun dari `masterJPG2.jpg` (pola) dan
`mockup1.png` (referensi outfit). Tanpa Blender: geometri dibuat parametrik dengan
Python, diekspor ke `outfit.glb`, ditampilkan lewat `<model-viewer>` sehingga bisa
diputar, di-zoom, dan dibuka dalam mode AR kamera di HP Android. Halaman juga memuat
makna setiap elemen motif, spesifikasi kain, dan desain statis beserta ukurannya.

## Isi

| File | Fungsi |
|---|---|
| `index.html` | Viewer (model-viewer), tombol Depan/Belakang, QR, bagian makna/spesifikasi/desain, sinkronisasi MQTT |
| `outfit.glb` | Model: mannequin + kemeja + rok (17 primitive, ±6.500 segitiga) |
| `textile.png` | Tekstur tenun, hasil posterize 16 warna dari `masterJPG2.jpg` |
| `assets/*.png` | Potongan motif (border, zigzag, matahari, batu, ombak) untuk daftar makna |
| `qr.png` | Hasil kompres dari `newBarcode.png`; menuju kreasi AR Assemblr (`asblr.com/s3a0Gz4`) |
| `scripts/build_glb.py` | Generator model + GLB (jalankan ulang kalau geometri diubah) |
| `masterJPG2.jpg`, `mockup1.png` | Sumber desain |

## Jalankan lokal

```bash
python3 -m http.server 8123   # lalu buka http://127.0.0.1:8123
```

## Bangun ulang model

```bash
python3 scripts/build_glb.py  # butuh Pillow
```

Semua ukuran dalam meter, Y ke atas, 1,74 m tinggi figur. Pola di-repeat 4× keliling
rok (gambar 128×416 memang seamless secara horizontal), sampler NEAREST supaya blok
pixel tetap tajam.

## Bagian terdistribusi

- **Klien edge**: browser HP/laptop, mengunduh `outfit.glb` (±196 KB) dari CDN GitHub Pages.
- **Cloud**: broker MQTT publik (`broker.emqx.io`, WSS 8084) sebagai perantara pesan.
- **Messaging**: publish/subscribe per ruang (`tenun/<room>/cam`, `.../presence`), QoS 0.
- **Sinkronisasi**: state kamera (theta, phi, radius, target) disiarkan ≤10 Hz; perangkat
  lain menerapkan state itu, sehingga semua penonton melihat sudut yang sama.
- **Keandalan**: heartbeat 4 s, presence kedaluwarsa 12 s, reconnect otomatis 2 s.
- **Efisiensi**: payload ±90 B, hanya dikirim saat kamera berubah; aset statis dari cache CDN.

## Halaman

1. **Viewer 3D** — mannequin + kemeja + rok, tombol Depan/Belakang, QR di pojok.
2. **Makna setiap elemen** — border, zigzag, matahari, Batu Karampuana, ombak; tiap
   baris memakai potongan pola asli sebagai swatch.
3. **Spesifikasi** — ukuran jadi 60 × 180 cm, teknik ATBM, bahan, warna dominan, penggunaan.
4. **Desain statis** — tampak datar pola dengan garis ukur 60 cm (lebar) dan 180 cm (panjang).

Font dan warna mengikuti tema situs (system-ui, `--ink` / `--body` / `--dim`, aksen `--accent`).

## Catatan penilaian

CPMK 03 mata kuliah AR/VR menyebut prototipe dibuat "menggunakan Unity atau Unreal
Engine". Proyek ini memakai jalur WebAR (WebXR + Scene Viewer Android) karena tidak
butuh instalasi, bisa dibuka langsung dari QR, dan model dibuat tanpa Blender/editor
3D. Konsekuensinya bukan nol: kalau dosen menuntut Unity/Unreal secara harfiah, klaim
ini perlu dikonfirmasi lebih dulu.

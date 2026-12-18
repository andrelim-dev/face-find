# FaceFind

FaceFind adalah aplikasi web untuk mencari foto yang memuat orang yang sama dari satu foto wajah referensi. Pengguna cukup memasukkan link folder Google Drive, mengunggah foto referensi, lalu mengunduh hasilnya dalam satu file ZIP. Tanpa registrasi atau login.

> **Status:** Rancangan Awal<br>
> Detail seperti ambang kemiripan (threshold), batas jumlah/ukuran gambar, dan masa berlaku sesi masih perlu ditentukan lewat pengujian.

Repositori ini terdiri dari dua bagian: `frontend/` (antarmuka web) dan `backend/` (REST API).

Rancangan arsitektur lengkap ada di [ARCHITECTURE.md](./ARCHITECTURE.md).

## Fitur

- Memasukkan link folder Google Drive **publik** (siapa saja yang memiliki link), termasuk semua subfolder di dalamnya.
- Indexing folder dilakukan satu kali per sesi dan bisa dipakai untuk beberapa foto referensi.
- Mencari gambar yang memuat wajah yang mirip dengan foto referensi, lengkap dengan skor kemiripan.
- Mengunduh hasil dalam satu ZIP. Struktur folder di dalam ZIP sama dengan folder root di Drive, tetapi hanya berisi foto yang cocok.
- Setiap pengguna mendapat sesi anonim yang terpisah. Data sesi otomatis dihapus saat kedaluwarsa atau saat pengguna menghapusnya.

## Cara Kerja

1. Pengguna menempelkan link folder Google Drive.
2. Backend membuat sesi anonim, membaca seluruh gambar di folder dan subfoldernya, lalu mendeteksi wajah pada setiap gambar.
3. Setiap wajah diubah menjadi _embedding_ (representasi numerik wajah) dan disimpan di database. Gambar asli tetap berada di Google Drive dan tidak disimpan di server.
4. Setelah indexing selesai, pengguna mengunggah foto referensi.
5. Backend membandingkan embedding referensi dengan embedding di sesi tersebut menggunakan cosine similarity.
6. Hasil ditampilkan, lalu pengguna dapat mengunduh semua gambar yang cocok dalam satu ZIP.

## Teknologi

| Komponen                      | Teknologi                            |
| ----------------------------- | ------------------------------------ |
| Frontend                      | Web (lihat folder `frontend/`)       |
| Backend API                   | FastAPI                              |
| Sumber gambar                 | Google Drive API                     |
| Deteksi dan pengenalan wajah  | InsightFace (model ArcFace)          |
| Pemrosesan gambar             | Pillow, NumPy                        |
| Database dan pencarian vektor | Supabase PostgreSQL + pgvector       |
| Deployment backend            | Hugging Face Spaces (Gradio ZeroGPU) |

## Endpoint API

Base path: `/api/v1`. Semua endpoint setelah pembuatan sesi memakai header `Authorization: Bearer <session_token>`.

| Method | Endpoint                          | Fungsi                                          |
| ------ | --------------------------------- | ----------------------------------------------- |
| POST   | `/sessions`                       | Membuat sesi dan memulai indexing folder        |
| GET    | `/sessions/{session_id}`          | Melihat status dan progres indexing             |
| DELETE | `/sessions/{session_id}`          | Menghapus sesi beserta datanya                  |
| POST   | `/sessions/{session_id}/searches` | Mengunggah foto referensi dan memulai pencarian |
| GET    | `/searches/{search_id}`           | Mengambil hasil pencarian                       |
| GET    | `/searches/{search_id}/download`  | Mengunduh hasil dalam ZIP                       |

## Menjalankan Secara Lokal

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # lalu isi nilainya
uvicorn app.main:app --reload
```

Variabel environment utama:

| Variabel                    | Keterangan                                                 |
| --------------------------- | ---------------------------------------------------------- |
| `SUPABASE_URL`              | URL project Supabase                                       |
| `SUPABASE_SERVICE_ROLE_KEY` | Kunci service role Supabase (rahasia, hanya untuk backend) |
| `GOOGLE_API_KEY`            | API key Google Drive untuk membaca folder publik           |
| `SESSION_TTL_MINUTES`       | Masa berlaku sesi                                          |

### Frontend

Petunjuk menjalankan frontend akan ditambahkan.

## Privasi dan Keterbatasan

- Embedding wajah termasuk data biometrik yang sensitif. Gunakan hanya pada foto yang memang boleh Anda proses.
- Embedding dan metadata dihapus saat sesi kedaluwarsa atau dihapus, dan foto referensi tidak disimpan setelah embedding dibuat.
- Skor kemiripan **bukan** bukti pasti identitas. Hasil bisa keliru (false positive/negative) tergantung kualitas foto, pencahayaan, sudut wajah, dan resolusi.
- Hanya folder Google Drive yang dibagikan sebagai "siapa saja yang memiliki link" yang dapat diproses.
- Jangan commit file `.env` atau kredensial apa pun ke repositori.
- Periksa lisensi model InsightFace sebelum aplikasi dipakai secara komersial.

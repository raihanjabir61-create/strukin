# PROJECT BRIEF --- STRUKIN

## Foto Struk, Jadi Laporan Keuangan

**Jenis dokumen:** Project brief, product requirements, technical
planning, dan instruksi kerja untuk AI coding assistant\
**Konteks:** Final Project Pemrograman Lanjut\
**Status:** Tahap perencanaan --- belum mulai implementasi\
**Bahasa utama dokumentasi:** Bahasa Indonesia\
**Nama aplikasi:** StrukIn

------------------------------------------------------------------------

# 1. Instruksi utama untuk AI yang akan membantu proyek

Anda berperan sebagai **software engineering assistant, system analyst,
solution architect, dan coding assistant** untuk membantu merancang
serta membangun proyek kuliah bernama **StrukIn**.

Dokumen ini adalah acuan utama proyek. Pahami seluruh isi dokumen
sebelum memberi rekomendasi atau membuat kode.

## 1.1 Aturan kerja yang wajib dipatuhi

1.  **Jangan langsung membuat kode atau menginisialisasi proyek.**
    Mulailah dengan memahami kebutuhan dan membantu menyelesaikan tahap
    perencanaan.
2.  Kerjakan proyek secara bertahap sesuai fase pada dokumen ini. Jangan
    melompati fase tanpa persetujuan pengguna.
3.  Pada awal setiap fase, jelaskan tujuan, keputusan yang dibutuhkan,
    dan hasil yang akan dihasilkan.
4.  Jangan mengubah ruang lingkup, teknologi inti, atau rancangan yang
    sudah disepakati tanpa menjelaskan alasan dan meminta persetujuan.
5.  Jangan menambahkan fitur yang tidak diperlukan hanya agar aplikasi
    terlihat kompleks.
6.  Prioritaskan implementasi yang **sederhana, dapat dijalankan secara
    lokal, mudah diuji, mudah didemonstrasikan, dan mudah dijelaskan
    saat Oral Code Defense**.
7.  Seluruh sepuluh materi praktikum yang diwajibkan harus terlihat
    implementasinya. Jangan hanya menuliskan nama teknologi di
    dokumentasi.
8.  Bedakan dengan jelas fitur bisnis StrukIn dari komponen yang dibuat
    khusus untuk memenuhi demonstrasi materi praktikum.
9.  Jangan mengarang hasil pengujian, skor Lighthouse, screenshot, data,
    atau keberhasilan implementasi. Semua hasil harus berasal dari
    pengujian nyata.
10. Jika ada informasi yang belum ditentukan, ajukan pertanyaan yang
    paling penting. Jangan membuat keputusan besar secara diam-diam.
11. Gunakan bahasa Indonesia yang jelas dan penjelasan teknis yang cocok
    untuk mahasiswa yang sedang mempelajari teknologi tersebut.
12. Setiap kode yang dibuat harus dijelaskan fungsi, lokasi file, cara
    menjalankan, cara menguji, dan alasan desainnya.
13. Jangan menggunakan layanan berbayar atau API eksternal sebagai
    ketergantungan wajib sebelum pengguna menyetujuinya. Utamakan opsi
    lokal atau mock/fallback untuk demonstrasi.
14. Jangan menyimpan API key, password, token, atau rahasia lain di
    source code maupun repository.
15. Setiap keputusan teknis harus mempertimbangkan instruksi tugas akhir
    Pemrograman Lanjut, bukan standar produksi perusahaan yang tidak
    diminta.

## 1.2 Cara memulai

Respons pertama setelah membaca dokumen ini harus berupa: - Ringkasan
pemahaman proyek. - Daftar keputusan yang sudah ditetapkan. - Daftar hal
yang masih perlu dikonfirmasi. - Usulan urutan perencanaan.

**Jangan membuat file kode, menjalankan perintah terminal, menginstal
dependency, atau membuat repository sebelum pengguna meminta masuk ke
tahap implementasi.**

------------------------------------------------------------------------

# 2. Ringkasan proyek

## 2.1 Nama dan judul

**Nama aplikasi:** StrukIn
**Tagline:** Foto Struk, Jadi Laporan Keuangan

**Judul proyek yang disarankan:**

> Pengembangan Aplikasi Web StrukIn untuk Pencatatan dan Monitoring
> Pengeluaran Otomatis Berbasis OCR dan Artificial Intelligence

Judul dapat disesuaikan setelah ruang lingkup final disetujui.

## 2.2 Deskripsi singkat

StrukIn adalah aplikasi web pencatatan pengeluaran pribadi. Pengguna
mengunggah foto struk belanja, kemudian sistem membaca teks pada gambar
menggunakan OCR dan membantu mengekstraksi informasi transaksi
menggunakan AI. Informasi yang diperoleh ditampilkan kepada pengguna
untuk diperiksa dan dikoreksi sebelum disimpan sebagai transaksi.

Data transaksi yang telah tersimpan dapat dikelola melalui fitur CRUD,
dikelompokkan berdasarkan kategori, dan disajikan dalam dashboard serta
laporan pengeluaran berdasarkan periode.

Aplikasi ini ditujukan sebagai proyek akademik yang mengintegrasikan
materi Pemrograman Lanjut. Karena itu, implementasi harus cukup lengkap
untuk mendemonstrasikan seluruh materi praktikum, tetapi tidak perlu
dibangun sebagai produk komersial atau sistem akuntansi profesional.

## 2.3 Masalah yang ingin diselesaikan

1.  Pencatatan pengeluaran secara manual membutuhkan waktu.
2.  Pengguna perlu memasukkan nama barang, harga, tanggal, dan total
    transaksi satu per satu.
3.  Pengeluaran yang tidak dicatat secara konsisten sulit dipantau.
4.  Pengguna kesulitan mengetahui kategori pengeluaran terbesar.
5.  Pengguna membutuhkan ringkasan pengeluaran berdasarkan periode.

## 2.4 Tujuan

1.  Membantu pengguna mencatat transaksi dari foto struk.
2.  Mengurangi input data transaksi secara manual melalui OCR dan AI.
3.  Memberikan kesempatan kepada pengguna untuk memeriksa dan
    memperbaiki hasil ekstraksi.
4.  Menyediakan pengelolaan transaksi dan detail barang.
5.  Menampilkan ringkasan pengeluaran dan laporan berdasarkan kategori
    serta periode.
6.  Menerapkan sepuluh materi praktikum Pemrograman Lanjut dalam satu
    aplikasi web terintegrasi.

## 2.5 Target pengguna

Pengguna utama adalah individu/masyarakat umum yang ingin mencatat dan
memantau pengeluaran pribadi.

Untuk lingkup tugas kuliah, sistem dapat menggunakan model satu akun
pengguna dengan data transaksi milik akun tersebut. Jika autentikasi
multi-user diterapkan, setiap data harus terisolasi berdasarkan
pemiliknya.

------------------------------------------------------------------------

# 3. Prinsip dan batasan proyek

## 3.1 Prinsip pengembangan

-   Academic project, bukan production-grade financial platform.
-   Sederhana tetapi menunjukkan integrasi teknologi yang benar.
-   Fitur inti harus berfungsi dan dapat didemonstrasikan.
-   Utamakan pemahaman kode oleh mahasiswa.
-   Perhitungan keuangan dilakukan secara deterministik oleh
    backend/database, bukan diserahkan kepada LLM.
-   AI digunakan untuk membantu membaca, mengekstraksi, dan
    mengategorikan informasi, bukan menjadi sumber kebenaran transaksi.
-   Pengguna harus dapat mengoreksi hasil OCR/AI.
-   Data contoh atau mock harus diberi penanda yang jelas.
-   Proses yang gagal harus ditangani dengan pesan yang informatif.

## 3.2 Fitur yang termasuk ruang lingkup

### Fitur inti

1.  Registrasi dan login sederhana.
2.  Upload foto struk.
3.  Pemrosesan teks menggunakan OCR.
4.  Ekstraksi informasi transaksi menggunakan AI atau adapter/mock yang
    dapat diganti.
5.  Evaluasi kelengkapan dan konsistensi hasil ekstraksi.
6.  Halaman pemeriksaan dan koreksi hasil ekstraksi.
7.  Penyimpanan struk dan transaksi.
8.  CRUD transaksi.
9.  Pengelolaan kategori.
10. Dashboard pengeluaran.
11. Laporan pengeluaran berdasarkan periode.
12. Audit log aktivitas aplikasi.
13. Retry dan fallback ketika layanan OCR/AI gagal.
14. Real-time monitoring menggunakan WebSocket.
15. Halaman CSR dan SSR untuk pengujian rendering.
16. Dokumentasi API dan pengujian.

### Fitur tambahan jika waktu mencukupi

-   Ekspor laporan ke CSV atau PDF.
-   Filter transaksi yang lebih lengkap.
-   Grafik perbandingan pengeluaran antarbulan.
-   Asisten tanya-jawab pengeluaran yang mengambil angka dari hasil
    query backend.

Fitur tambahan tidak boleh menghambat pemenuhan fitur wajib.

## 3.3 Di luar ruang lingkup

-   Integrasi rekening bank.
-   Pembayaran atau transfer uang.
-   Sistem perpajakan.
-   Akuntansi bisnis lengkap.
-   Prediksi investasi atau rekomendasi keuangan profesional.
-   Aplikasi mobile native.
-   Integrasi marketplace.
-   Sinkronisasi otomatis dengan aplikasi perbankan.
-   Sistem multi-cabang atau multi-perusahaan.

------------------------------------------------------------------------

# 4. Pengguna, aktor, dan hak akses

## 4.1 Aktor utama

**Pengguna** - Mendaftar dan login. - Mengunggah foto struk. - Melihat
status pemrosesan. - Memeriksa hasil ekstraksi. - Mengoreksi data
transaksi. - Menyimpan transaksi. - Melihat, mengubah, dan menghapus
transaksi miliknya. - Melihat dashboard dan laporan.

**Sistem** - Membaca teks pada foto struk. - Mengekstraksi informasi
transaksi. - Mengevaluasi hasil ekstraksi. - Menjalankan retry/fallback
ketika layanan gagal. - Menghitung statistik pengeluaran. - Mencatat
audit log. - Mengirim informasi real-time.

Untuk versi tugas, tidak perlu membuat banyak role. Admin khusus hanya
dibuat jika memang dibutuhkan untuk demonstrasi.

## 4.2 Aturan kepemilikan data

-   Pengguna hanya boleh melihat dan mengubah transaksi miliknya.
-   Backend harus memeriksa kepemilikan data pada setiap operasi detail,
    update, dan delete.
-   Jangan hanya mengandalkan penyembunyian tombol pada frontend.
-   Jika belum menerapkan multi-user, jelaskan batasan tersebut dalam
    dokumentasi.

------------------------------------------------------------------------

# 5. Alur proses bisnis utama

## 5.1 Alur scan struk

1.  Pengguna login.
2.  Pengguna membuka halaman upload struk.
3.  Pengguna memilih foto struk.
4.  Frontend mengirim file ke backend melalui REST API.
5.  Backend memvalidasi format, ukuran, dan file yang diterima.
6.  Backend membuat identitas task pemrosesan.
7.  Backend menjalankan OCR untuk membaca teks dari gambar.
8.  Hasil OCR dikirim ke komponen AI extractor untuk disusun menjadi
    data terstruktur.
9.  AI evaluator memeriksa kelengkapan dan konsistensi hasil.
10. Jika layanan gagal, mekanisme retry dijalankan; jika seluruh
    percobaan gagal, sistem memakai fallback yang ditandai.
11. Hasil ekstraksi dikirim ke frontend.
12. Pengguna memeriksa nama toko, tanggal, barang, harga, kategori, dan
    total.
13. Pengguna memperbaiki informasi yang salah atau tidak terbaca.
14. Pengguna menyetujui penyimpanan.
15. Backend menyimpan transaksi ke database.
16. Dashboard memperbarui ringkasan pengeluaran.

## 5.2 Status pemrosesan yang disarankan

Gunakan status yang konsisten, misalnya: - `uploaded` -
`ocr_processing` - `ocr_completed` - `ai_extracting` - `evaluating` -
`waiting_for_review` - `saved` - `failed` - `fallback_used`

Status dapat disederhanakan jika diperlukan, tetapi transisi status
harus jelas dan terdokumentasi.

## 5.3 Alur pengelolaan transaksi

1.  Pengguna membuka daftar transaksi.
2.  Frontend meminta data ke backend.
3.  Backend mengambil data dari database sesuai pengguna dan filter.
4.  Pengguna dapat membuka detail transaksi.
5.  Pengguna dapat mengubah tanggal, toko, kategori, item, harga, atau
    catatan.
6.  Pengguna dapat menghapus transaksi setelah konfirmasi.
7.  Perubahan penting dicatat pada audit log.

## 5.4 Alur dashboard dan laporan

Dashboard menampilkan sekurang-kurangnya: - Total pengeluaran pada
periode terpilih. - Jumlah transaksi. - Rata-rata nilai transaksi
(opsional). - Pengeluaran per kategori. - Daftar transaksi terbaru. -
Grafik pengeluaran harian atau bulanan.

Laporan menampilkan ringkasan transaksi berdasarkan periode. Filter
minimal: bulan dan tahun.

**Aturan penting:** penjumlahan total, pengelompokan kategori, dan
statistik harus dihitung oleh backend/database dengan query atau fungsi
matematika biasa. Jangan meminta LLM menghitung angka keuangan dari teks
bebas.

------------------------------------------------------------------------

# 6. Functional Requirements

  -----------------------------------------------------------------------
  ID                      Kebutuhan fungsional    Prioritas
  ----------------------- ----------------------- -----------------------
  FR-01                   Pengguna dapat          Wajib
                          registrasi dan login    

  FR-02                   Pengguna dapat          Wajib
                          mengunggah foto struk   

  FR-03                   Sistem memvalidasi file Wajib
                          yang diunggah           

  FR-04                   Sistem membaca teks     Wajib
                          struk dengan OCR        

  FR-05                   Sistem mengekstraksi    Wajib
                          data transaksi menjadi  
                          struktur terstandar     

  FR-06                   Sistem mengevaluasi     Wajib
                          kelengkapan hasil       
                          ekstraksi               

  FR-07                   Pengguna dapat          Wajib
                          memeriksa dan           
                          mengoreksi hasil        
                          ekstraksi               

  FR-08                   Pengguna dapat          Wajib
                          menyimpan hasil sebagai 
                          transaksi               

  FR-09                   Pengguna dapat melihat  Wajib
                          daftar dan detail       
                          transaksi               

  FR-10                   Pengguna dapat          Wajib
                          menambah, mengubah, dan 
                          menghapus transaksi     

  FR-11                   Sistem menyediakan      Wajib
                          kategori pengeluaran    

  FR-12                   Dashboard menampilkan   Wajib
                          ringkasan pengeluaran   

  FR-13                   Sistem menghasilkan     Wajib
                          laporan berdasarkan     
                          periode                 

  FR-14                   Sistem mencatat         Wajib
                          aktivitas penting ke    
                          audit log               

  FR-15                   Sistem menerapkan retry Wajib
                          dan fallback untuk      
                          layanan                 
                          eksternal/internal yang 
                          dapat gagal             

  FR-16                   Sistem menyediakan      Wajib
                          real-time monitoring    
                          melalui WebSocket       

  FR-17                   Sistem menyediakan      Wajib
                          halaman CSR dan SSR     

  FR-18                   Sistem menyediakan      Wajib
                          dokumentasi API         

  FR-19                   Sistem menyediakan      Wajib
                          pengujian otomatis      
                          untuk logika penting    

  FR-20                   Sistem menyediakan      Tambahan
                          ekspor laporan          
  -----------------------------------------------------------------------

------------------------------------------------------------------------

# 7. Non-Functional Requirements

1.  **Usability:** tampilan mudah dipahami dan alur upload tidak
    membingungkan.
2.  **Reliability:** kegagalan OCR/AI tidak boleh membuat seluruh
    aplikasi berhenti.
3.  **Maintainability:** backend menggunakan layered architecture dan
    prinsip SOLID.
4.  **Security:** validasi backend, password hashing, pembatasan akses
    data, CORS, dan environment variable.
5.  **Data integrity:** transaksi dan detail item memiliki relasi serta
    aturan integritas.
6.  **Testability:** logika utama dapat diuji secara terpisah.
7.  **Performance:** dashboard menggunakan query yang wajar; CSR/SSR
    diukur dengan Lighthouse.
8.  **Transparency:** hasil fallback dan data simulasi diberi penanda.
9.  **Local execution:** aplikasi dapat dijalankan dan didemonstrasikan
    pada komputer lokal.

------------------------------------------------------------------------

# 8. Rancangan teknologi

Teknologi berikut adalah rekomendasi awal dan perlu dikonfirmasi sebelum
implementasi.

  -----------------------------------------------------------------------
  Komponen                Pilihan awal            Peran
  ----------------------- ----------------------- -----------------------
  Bahasa backend          Python                  Business logic dan API

  Backend framework       FastAPI                 REST API

  Validasi                Pydantic                Validasi
                                                  request/response

  ORM                     SQLAlchemy              Integrasi database

  Database                PostgreSQL              Penyimpanan relasional

  Migration               Alembic                 Perubahan skema
                                                  database

  Frontend                Next.js + TypeScript    Antarmuka web

  Styling                 Tailwind CSS            Styling UI

  WebSocket server        Node.js + Socket.IO     Real-time monitoring
                                                  sesuai materi

  OCR                     Tesseract               Membaca teks gambar

  AI extractor            Adapter untuk model/API Mengubah hasil OCR
                          multimodal              menjadi data
                                                  terstruktur

  AI evaluator praktikum  MockAIEvaluator         Evaluasi simulasi
                                                  terstruktur

  Testing backend         Pytest                  Pengujian Python

  Testing frontend        Vitest/Jest             Pengujian
                                                  JavaScript/TypeScript

  Version control         Git + GitHub            Pengelolaan versi

  CI                      GitHub Actions          Lint, test, build

  API docs                Swagger/OpenAPI         Dokumentasi endpoint
  -----------------------------------------------------------------------

## 8.1 Catatan arsitektur penting

-   FastAPI menjadi backend utama untuk REST API dan business logic.
-   Node.js + Socket.IO menjadi server WebSocket terpisah karena materi
    praktikum meminta penggunaan JavaScript dengan Node.js dan
    WebSocket/Socket.IO.
-   Next.js digunakan untuk memperlihatkan CSR dan SSR.
-   PostgreSQL menjadi database relasional utama.
-   OCR dan AI extractor dibuat di belakang interface/adapter agar
    implementasinya dapat diganti.
-   Mock provider harus tersedia untuk pengujian tanpa layanan
    eksternal.
-   Jangan membuat dua sumber data utama. PostgreSQL tetap menjadi
    sumber data transaksi.
-   File gambar dapat disimpan pada folder lokal untuk demonstrasi.
    Database menyimpan metadata dan lokasi file, bukan harus menyimpan
    byte gambar langsung.

------------------------------------------------------------------------

# 9. Rancangan arsitektur logis

Alur komponen utama:

``` text
USER
 |
 v
NEXT.JS FRONTEND (TypeScript)
 |                         |
 | HTTP REST API           | WebSocket
 v                         v
FASTAPI BACKEND          NODE.JS SOCKET.IO
 |                         |
 |                         +-- Online client count
 |                         +-- Timestamp
 |                         +-- Periodic server push
 |                         +-- Monitoring events
 |
 +-- Presentation Layer
 |
 +-- Business Logic Layer
 |     +-- Receipt Processing Service
 |     +-- OCR Adapter
 |     +-- AI Extraction Adapter
 |     +-- AI Evaluator
 |     +-- Retry & Fallback
 |     +-- Report Service
 |
 +-- Data Access Layer
       |
       v
   SQLAlchemy ORM
       |
       v
   POSTGRESQL DATABASE
```

Alur upload:

``` text
Upload image
    |
    v
FastAPI validates file
    |
    v
OCR reads text
    |
    v
AI extractor structures receipt data
    |
    v
AI evaluator checks completeness/consistency
    |
    v
Frontend displays review form
    |
    v
User confirms/corrects
    |
    v
FastAPI saves transaction
    |
    v
PostgreSQL
    |
    v
Dashboard/report query
```
WebSocket digunakan untuk monitoring real-time. Status pemrosesan struk
dapat dikirim sebagai event tambahan, tetapi tidak menggantikan
persyaratan online client count, timestamp, dan server push berkala.

------------------------------------------------------------------------

# 10. Rancangan database awal

Minimal empat tabel yang saling berhubungan diwajibkan oleh tugas.
Rancangan awal StrukIn menggunakan enam tabel inti.

## 10.1 Tabel `users`

  Kolom           Tipe konseptual   Keterangan
  --------------- ----------------- -----------------------------
  id              UUID / integer    Primary key
  name            string            Nama pengguna
  email           string            Email unik
  password_hash   string            Password yang telah di-hash
  created_at      timestamp         Waktu pembuatan

## 10.2 Tabel `receipts`

  Kolom               Tipe konseptual   Keterangan
  ------------------- ----------------- ---------------------------
  id                  UUID / integer    Primary key
  user_id             FK users.id       Pemilik struk
  image_path          string            Lokasi file gambar
  store_name          string            Nama toko hasil ekstraksi
  receipt_date        date              Tanggal struk
  ocr_text            text              Teks OCR
  processing_status   string            Status proses
  source_type         string            actual / fallback / mock
  created_at          timestamp         Waktu upload

## 10.3 Tabel `categories`

  -----------------------------------------------------------------------
  Kolom                   Tipe konseptual         Keterangan
  ----------------------- ----------------------- -----------------------
  id                      UUID / integer          Primary key

  user_id                 FK users.id, nullable   Pemilik kategori atau
                          sesuai desain           kategori umum

  name                    string                  Nama kategori

  description             string                  Deskripsi opsional
  -----------------------------------------------------------------------

Kategori awal yang dapat digunakan: - Makanan dan Minuman - Kebutuhan
Rumah Tangga - Kesehatan - Transportasi - Perawatan Pribadi - Hiburan -
Lainnya

## 10.4 Tabel `transactions`

  -----------------------------------------------------------------------
  Kolom                   Tipe konseptual         Keterangan
  ----------------------- ----------------------- -----------------------
  id                      UUID / integer          Primary key

  user_id                 FK users.id             Pemilik transaksi

  receipt_id              FK receipts.id,         Sumber struk
                          nullable sesuai         
                          kebutuhan               

  category_id             FK categories.id        Kategori utama

  transaction_date        date                    Tanggal transaksi

  store_name              string                  Nama toko

  total_amount            decimal                 Total transaksi

  notes                   text                    Catatan opsional

  created_at              timestamp               Waktu dibuat

  updated_at              timestamp               Waktu diubah
  -----------------------------------------------------------------------

## 10.5 Tabel `transaction_items`

  Kolom            Tipe konseptual      Keterangan
  ---------------- -------------------- -----------------------
  id               UUID / integer       Primary key
  transaction_id   FK transactions.id   Transaksi induk
  item_name        string               Nama barang
  quantity         decimal/integer      Jumlah
  unit_price       decimal              Harga satuan
  subtotal         decimal              Jumlah x harga satuan

## 10.6 Tabel `audit_logs`

  Kolom         Tipe konseptual         Keterangan
  ------------- ----------------------- --------------------------
  id            UUID / integer          Primary key
  user_id       FK users.id, nullable   Pengguna terkait
  ip_address    string                  IP request
  endpoint      string                  Endpoint yang diakses
  method        string                  HTTP method
  status_code   integer                 Status response
  action        string                  Aktivitas bisnis
  details       JSON/text               Detail aman yang relevan
  created_at    timestamp               Timestamp aktivitas

## 10.7 Relasi konseptual

``` text
USERS 1 -------- N RECEIPTS
USERS 1 -------- N TRANSACTIONS
USERS 1 -------- N AUDIT_LOGS
CATEGORIES 1 --- N TRANSACTIONS
RECEIPTS 1 ----- 0..1 TRANSACTIONS (sesuaikan aturan desain)
TRANSACTIONS 1 - N TRANSACTION_ITEMS
```

Catatan: - Relasi final harus diputuskan saat pembuatan ERD. - Gunakan
tipe `Decimal/Numeric` untuk nilai uang, bukan floating point biasa. -
Tentukan kebijakan penghapusan data dengan hati-hati agar relasi tidak
rusak. - Hindari duplikasi data yang tidak diperlukan. - Audit log
jangan menyimpan password, token, atau isi sensitif.

------------------------------------------------------------------------

# 11. Rancangan REST API

Nama endpoint berikut merupakan rancangan awal. Endpoint final harus
konsisten dan didokumentasikan melalui Swagger/OpenAPI.

## 11.1 Authentication

  Method   Endpoint               Fungsi
  -------- ---------------------- ----------------------
  POST     `/api/auth/register`   Registrasi
  POST     `/api/auth/login`      Login
  GET      `/api/auth/me`         Informasi akun aktif

## 11.2 Receipt

  --------------------------------------------------------------------------------------
  Method                  Endpoint                               Fungsi
  ----------------------- -------------------------------------- -----------------------
  POST                    `/api/receipts/upload`                 Upload dan mulai
                                                                 pemrosesan struk

  GET                     `/api/receipts`                        Daftar struk

  GET                     `/api/receipts/{receipt_id}`           Detail struk

  GET                     `/api/receipts/{receipt_id}/result`    Hasil ekstraksi

  POST                    `/api/receipts/{receipt_id}/confirm`   Konfirmasi hasil
                                                                 menjadi transaksi

  DELETE                  `/api/receipts/{receipt_id}`           Hapus struk sesuai
                                                                 aturan
  --------------------------------------------------------------------------------------

## 11.3 Transactions

  --------------------------------------------------------------------------------------
  Method                  Endpoint                               Fungsi
  ----------------------- -------------------------------------- -----------------------
  POST                    `/api/transactions`                    Membuat transaksi
                                                                 manual

  GET                     `/api/transactions`                    Daftar transaksi dan
                                                                 filter

  GET                     `/api/transactions/{transaction_id}`   Detail transaksi

  PUT/PATCH               `/api/transactions/{transaction_id}`   Mengubah transaksi

  DELETE                  `/api/transactions/{transaction_id}`   Menghapus transaksi
  --------------------------------------------------------------------------------------

## 11.4 Categories

  ---------------------------------------------------------------------------------
  Method                  Endpoint                          Fungsi
  ----------------------- --------------------------------- -----------------------
  GET                     `/api/categories`                 Daftar kategori

  POST                    `/api/categories`                 Membuat kategori jika
                                                            fitur ini diaktifkan

  PUT/PATCH               `/api/categories/{category_id}`   Mengubah kategori

  DELETE                  `/api/categories/{category_id}`   Menghapus kategori jika
                                                            tidak melanggar relasi
  ---------------------------------------------------------------------------------

## 11.5 Dashboard dan laporan

  Method   Endpoint                      Fungsi
  -------- ----------------------------- ------------------------
  GET      `/api/dashboard/summary`      Ringkasan pengeluaran
  GET      `/api/dashboard/categories`   Total per kategori
  GET      `/api/dashboard/trends`       Tren pengeluaran
  GET      `/api/reports/monthly`        Laporan bulanan
  GET      `/api/reports/transactions`   Data laporan transaksi

## 11.6 Audit dan monitoring

  Method   Endpoint            Fungsi
  -------- ------------------- ------------------------------------------
  GET      `/api/audit-logs`   Melihat riwayat aktivitas yang diizinkan

WebSocket: - `ws://localhost:<port>/socket.io/...` jika memakai
Socket.IO. - Detail path, event, dan payload ditentukan saat desain
teknis.

## 11.7 Contoh bentuk data hasil ekstraksi

Contoh berikut hanya ilustrasi struktur data, bukan data transaksi
nyata:

``` json
{
  "store_name": "Contoh Minimarket",
  "transaction_date": "2026-12-14",
  "items": [
    {
      "item_name": "Air Mineral",
      "quantity": 1,
      "unit_price": 5000,
      "subtotal": 5000,
      "suggested_category": "Makanan dan Minuman"
    },
    {
      "item_name": "Roti",
      "quantity": 1,
      "unit_price": 12000,
      "subtotal": 12000,
      "suggested_category": "Makanan dan Minuman"
    }
  ],
  "total_amount": 17000,
  "extraction_source": "ocr_ai",
  "needs_user_review": true
}
```

Backend harus memvalidasi: - Nama toko dan tanggal, jika wajib pada
aturan final. - Harga dan kuantitas tidak negatif. - Subtotal sesuai
kuantitas dikalikan harga satuan, dengan toleransi/aturan pembulatan
yang jelas. - Total transaksi konsisten dengan item atau diberi
peringatan jika tidak cocok. - Mata uang menggunakan format yang
konsisten.

Jangan langsung menyimpan hasil AI tanpa pemeriksaan dan konfirmasi
pengguna.

------------------------------------------------------------------------

# 12. Pemetaan seluruh 10 materi praktikum

Bagian ini wajib menjadi checklist implementasi. Acuan utama adalah soal
Final Project Pemrograman Lanjut.
## Materi 1 --- Python Immutable Data Structure & Audit Log

**Ketentuan tugas:** - Buat `LogEntry` menggunakan `namedtuple` dengan
field `ip_address`, `endpoint`, dan `status_code` integer. - Buat
interface `ILogTracker` menggunakan `abc.ABC`. - Method abstrak:
`record_log(entry)` dan `get_frequency_by_status()`. - Implementasikan
`MemoryLogTracker`. - Gunakan `Counter`, `defaultdict(list)`, dan
`set`. - Tampilkan total request, jumlah per status code, endpoint per
status, IP unik, dan riwayat aktivitas. - Integrasikan audit log dengan
aktivitas aplikasi. - Simpan riwayat secara permanen ke database.

**Penerapan StrukIn:** Catat aktivitas upload, pemrosesan, konfirmasi,
pembuatan transaksi, perubahan, penghapusan, dan request gagal.

**Catatan implementasi:** `MemoryLogTracker` tetap harus ada untuk
menunjukkan struktur data di memori. Penyimpanan permanen menggunakan
repository database. Jangan mengganti salah satunya dengan yang lain.

**Bukti pengujian:** - Request berhasil dan gagal. - Contoh status 200,
404, dan 500. - Counter dan daftar endpoint sesuai. - IP unik
terhitung. - Riwayat tersimpan di database.

## Materi 2 --- Lima Prinsip SOLID

Terapkan dan buktikan: - SRP: kelas memiliki satu tanggung jawab
utama. - OCP: sistem dapat diperluas dengan implementasi baru tanpa
mengubah logika utama. - LSP: implementasi dapat menggantikan abstraksi
sesuai kontraknya. - ISP: interface dipisah sesuai tanggung jawab. -
DIP: kelas utama bergantung pada abstraksi dan memakai constructor
injection.

**Contoh abstraksi:** - `IOCRProvider` - `IReceiptExtractor` -
`IAIEvaluator` - `ITransactionRepository` - `IReportGenerator` -
`IDataExporter` jika ekspor dibuat.

**Contoh implementasi:** - `TesseractOCR` dan `MockOCR`. -
`MockAIEvaluator` dan evaluator alternatif. - Implementasi repository
yang sesuai kebutuhan.

Minimal satu interface harus memiliki dua implementasi konkret dan
ditambah satu implementasi baru untuk menunjukkan OCP sesuai ketentuan
soal. Jangan menggunakan `isinstance()` untuk memilih implementasi.

**Bukti pengujian:** Pengujian terpisah untuk SRP, OCP, LSP, ISP, DIP,
dependency injection, dan polymorphism.

## Materi 3 --- Git Version Control & Environment Configuration

Wajib: - Inisialisasi Git. - `.gitignore` minimal melindungi `.venv/`,
`__pycache__/`, `*.pyc`, `.env`, `node_modules/`, `dist/`, dan
`build/`. - Buat `.env.example`. - Buat `.env` lokal. - Gunakan
`python-dotenv`. - Baca variabel `SECRET_TOKEN` tanpa menampilkan nilai
rahasianya. - Buat commit awal pada `main`. - Buat branch
`feat/audit-log`. - Commit fitur audit log. - Merge ke `main`
menggunakan `--no-ff`. - Buat tag `v1.0.0`. - Gunakan branch terpisah
untuk fitur penting lainnya.

Contoh branch: - `feat/authentication` - `feat/database` - `feat/api` -
`feat/receipt-processing` - `feat/websocket` - `feat/ai-evaluator` -
`feat/csr-ssr`

**Bukti:** screenshot repository, commit, branch, merge, tag,
`.gitignore`, dan `.env.example`.

Jangan pernah commit `.env` atau kredensial.

## Materi 4 --- Layered Architecture & Error Handling

Struktur tanggung jawab:

**Presentation layer** - Menerima request. - Memvalidasi dan mengarahkan
input ke service. - Mengembalikan response. - Menangani domain error
menjadi HTTP response yang tepat.

**Business logic layer** - Aturan pemrosesan struk. - Validasi aturan
transaksi. - Kategorisasi. - Perhitungan laporan. - Orkestrasi OCR, AI,
evaluator, retry, dan fallback.

**Data access layer** - Repository untuk users, receipts, transactions,
categories, audit logs. - CRUD database menggunakan ORM.

Minimal dua aturan bisnis StrukIn: 1. Nilai uang dan kuantitas tidak
boleh negatif; aturan nilai nol harus ditetapkan secara eksplisit. 2.
Hasil ekstraksi harus diperiksa dan dikonfirmasi sebelum menjadi
transaksi final.

Aturan tambahan: - Transaksi harus dimiliki pengguna yang melakukan
operasi. - Total transaksi harus konsisten atau ditandai untuk
diperiksa. - Data yang tidak ditemukan menghasilkan domain error yang
sesuai.

Buat custom exception, misalnya: - `ReceiptNotFoundError` -
`InvalidReceiptFileError` - `ExtractionFailedError` -
`TransactionNotFoundError` - `TransactionValidationError`

Jangan membiarkan unhandled exception menghentikan aplikasi.

## Materi 5 --- Database Design & Integration

Wajib: - Pilih PostgreSQL atau MySQL dan jelaskan alasan. - Buat ERD
minimal empat tabel yang saling berhubungan. - Tentukan PK, FK, relasi,
dan integritas data. - Hubungkan backend melalui ORM. - Buat
model/entity. - Buat migration menggunakan Alembic atau sejenisnya. -
Gunakan environment variable untuk koneksi. - Terapkan CRUD. - Uji
penyimpanan, pengambilan, perubahan, penghapusan, FK, data tidak
ditemukan, dan data tidak valid.

Rancangan awal StrukIn: `users`, `receipts`, `categories`,
`transactions`, `transaction_items`, `audit_logs`.

## Materi 6 --- REST API & Validasi Pydantic dengan FastAPI

Wajib: - POST untuk membuat data. - GET untuk mengambil data. -
PUT/PATCH untuk memperbarui. - DELETE untuk menghapus. - Request model
Pydantic. - Validasi setiap field. - Simpan data valid ke database. -
POST berhasil mengembalikan HTTP 201. - GET berhasil mengembalikan HTTP
200. - Dokumentasi Swagger UI pada `/docs`. - Uji request valid, field
kosong, tipe salah, nilai di luar batas, dan duplikasi jika relevan.

Pilih skema Pydantic yang sesuai domain StrukIn, misalnya: -
`ReceiptUploadResponse` - `ReceiptExtractionResult` -
`TransactionCreate` - `TransactionUpdate` - `TransactionResponse` -
`DashboardSummary`

## Materi 7 --- AI Evaluator dengan Pydantic dan Abstract Interface

**Jangan menyamakan AI Evaluator dengan OCR/AI extractor.**

-   OCR: membaca tulisan pada gambar.
-   AI extractor: menyusun teks menjadi field transaksi.
-   AI evaluator: mengevaluasi kualitas/kelengkapan hasil ekstraksi
    sesuai skema tugas.

Wajib: - Buat model Pydantic `GradingSummary` dengan `grade` A/B/C/D,
`similarity_score` 0.0--1.0, dan `notes`. - Buat interface
`IAIEvaluator` menggunakan `abc.ABC`. - Buat `MockAIEvaluator`. - Mock
menghasilkan evaluasi simulasi. - Validasi output dengan Pydantic. -
Service memanggil evaluator melalui interface. - Evaluator dapat diganti
tanpa mengubah service. - Uji hasil valid, output tidak valid, dan
pergantian implementasi.

**Penyesuaian konteks StrukIn:** Evaluator dapat mensimulasikan
penilaian kelengkapan/kemiripan hasil ekstraksi struk dengan data acuan.
Jelaskan bahwa skor ini adalah skor evaluasi simulasi, bukan jaminan
kebenaran transaksi.

Jangan mengklaim mock evaluator sebagai AI produksi.

## Materi 8 --- Retry, Exponential Backoff & Fallback

Wajib: - Retry menggunakan exponential backoff. - Maksimal tiga kali
retry setelah percobaan awal. - Jeda bertambah bertahap. - Retry hanya
untuk kegagalan yang layak dicoba kembali. - Jika seluruh retry gagal,
jalankan fallback. - Fallback memakai logika lokal atau data simulasi. -
Tandai hasil fallback. - Catat proses dalam structured JSON log.

Minimal field log: - timestamp - service_name - attempt_number -
attempt_status - error_information - fallback_activated

Empat skenario pengujian: 1. Layanan berhasil pada percobaan pertama. 2.
Layanan gagal sementara lalu berhasil. 3. Layanan gagal sampai retry
habis. 4. Fallback berhasil memberikan hasil.

**Penerapan StrukIn:** Terapkan pada layanan OCR/AI extractor yang dapat
gagal. Mock provider dapat digunakan untuk memaksa skenario kegagalan
saat pengujian.

Jangan melakukan retry tanpa batas. Jangan retry kesalahan input
permanen seperti file yang tidak valid.

## Materi 9 --- WebSocket & Real-Time Monitoring

Soal secara khusus meminta JavaScript dengan Node.js dan WebSocket atau
Socket.IO.

Buat server WebSocket terpisah dari FastAPI.

Wajib menampilkan: - Timestamp pesan. - Jumlah klien/pengguna online. -
Perubahan jumlah saat klien terhubung. - Perubahan jumlah saat klien
terputus. - Riwayat pesan. - Status koneksi. - Server push otomatis
setiap lima detik. - Data push diterima semua klien terhubung. -
Pengujian minimal dua browser atau dua klien.

**Penerapan StrukIn:** Buat halaman `/monitoring` yang menampilkan
status layanan dan aktivitas real-time. Event tambahan dapat berupa: -
`client_connected` - `client_disconnected` - `online_count` -
`server_update` - `receipt_processing_update`

Contoh payload konseptual:

``` json
{
  "event": "server_update",
  "timestamp": "2026-12-17T10:15:30Z",
  "online_count": 2,
  "message": "Monitoring StrukIn diperbarui"
}
```

Gunakan `setInterval` pada server sesuai instruksi tugas. Pastikan
interval dibersihkan bila server dihentikan dengan benar.

**Penting:** WebSocket untuk status scan saja belum memenuhi semua
ketentuan materi 9. Online count dan push berkala lima detik harus tetap
dibuat.

## Materi 10 --- CSR, SSR & Lighthouse

Buat dua halaman yang menampilkan informasi dashboard sebanding.

**CSR `/csr`:** - Server mengirim HTML awal. - Browser mengambil data
utama melalui JavaScript/API. - Ada loading state. - Data muncul setelah
API merespons. - Ada error state jika API gagal.

**SSR `/ssr`:** - Server menyusun HTML beserta data sebelum dikirim ke
browser. - Informasi utama sudah tersedia pada HTML awal. - Tidak perlu
menunggu fetch dari browser untuk menampilkan data awal.

Gunakan kemampuan Next.js atau mekanisme SSR JavaScript yang sesuai.

**Lighthouse:** - Uji `/csr` dan `/ssr`. - Gunakan Fast 3G. - Catat
FCP. - Catat LCP. - Catat Performance Score. - Sertakan screenshot. -
Analisis hasil secara jujur; jangan mengasumsikan SSR selalu lebih
cepat.

Kedua halaman harus menampilkan data yang sebanding agar perbandingan
adil.

------------------------------------------------------------------------

# 13. Rancangan AI dan OCR

## 13.1 Pembagian tanggung jawab

**OCR** - Input: foto struk. - Output: teks mentah yang terbaca. - Tidak
bertanggung jawab menyimpan transaksi.

**AI extractor** - Input: teks OCR dan konteks yang diperlukan. -
Output: data terstruktur seperti toko, tanggal, item, kuantitas, harga,
dan total. - Output harus divalidasi dengan Pydantic.

**AI evaluator** - Mengevaluasi kelengkapan/konsistensi hasil ekstraksi
sesuai skema praktikum. - Implementasi minimal menggunakan
`MockAIEvaluator`.

**Backend/business logic** - Memeriksa aturan bisnis. - Menghitung ulang
subtotal dan total. - Mengatur retry/fallback. - Menunggu konfirmasi
pengguna. - Menyimpan data ke database.

## 13.2 Skema ekstraksi yang diharapkan

``` json
{
  "store_name": "Nama Toko",
  "transaction_date": "YYYY-MM-DD",
  "items": [
    {
      "item_name": "Nama Barang",
      "quantity": 1,
      "unit_price": 10000,
      "subtotal": 10000,
      "suggested_category": "Makanan dan Minuman"
    }
  ],
  "total_amount": 10000,
  "notes": [],
  "needs_user_review": true
}
```

Skema final harus mempertimbangkan variasi struk. Jangan menganggap
seluruh struk memiliki format yang sama.

## 13.3 Penanganan ketidakpastian

-   Jika teks tidak terbaca, jangan menebak dengan yakin.
-   Jika tanggal tidak ditemukan, tandai kosong/perlu pemeriksaan sesuai
    aturan schema.
-   Jika total tidak cocok dengan jumlah item, tampilkan peringatan.
-   Jika kategori tidak yakin, gunakan kategori `Lainnya` atau minta
    pengguna memilih.
-   Pengguna harus dapat mengedit seluruh field yang relevan.
-   Simpan informasi apakah hasil berasal dari provider nyata, mock,
    atau fallback.

## 13.4 Pilihan provider

Mulai dari desain interface dan mock agar alur sistem dapat diuji tanpa
API key. Setelah alur stabil, pilih OCR/model yang benar-benar dapat
dijalankan pada lingkungan pengguna. Sebelum memakai layanan eksternal
berbayar, minta persetujuan.

------------------------------------------------------------------------

# 14. Struktur folder yang disarankan

Struktur ini adalah rancangan awal. Sesuaikan bila ada alasan teknis
yang jelas, tetapi jangan menghilangkan pemisahan tanggung jawab.

``` text
strukin/
|
|-- frontend/
|   |-- app/
|   |   |-- (auth)/
|   |   |-- dashboard/
|   |   |-- receipts/
|   |   |-- transactions/
|   |   |-- reports/
|   |   |-- monitoring/
|   |   |-- csr/
|   |   |-- ssr/
|   |-- components/
|   |-- lib/
|   |-- services/
|   |-- types/
|   |-- package.json
|
|-- backend/
|   |-- app/
|   |   |-- presentation/
|   |   |   |-- routes/
|   |   |   |-- handlers/
|   |   |-- business_logic/
|   |   |   |-- services/
|   |   |   |-- interfaces/
|   |   |   |-- exceptions.py
|   |   |-- data_access/
|   |   |   |-- repositories/
|   |   |-- models/
|   |   |-- schemas/
|   |   |-- database/
|   |   |-- audit_log/
|   |   |-- ai_evaluator/
|   |   |-- receipt_processing/
|   |   |-- retry_fallback/
|   |   |-- tests/
|   |   |-- main.py
|   |-- alembic/
|   |-- requirements.txt
|
|-- websocket-server/
|   |-- src/
|   |-- server.js
|   |-- package.json
|
|-- storage/
|   |-- receipts/
|
|-- docs/
|   |-- PRD.md
|   |-- USE-CASE.md
|   |-- ERD.md
|   |-- CLASS-DIAGRAM.md
|   |-- API-DOCUMENTATION.md
|   |-- ARCHITECTURE.md
|   |-- TEST-PLAN.md
|
|-- logs/
|
|-- .env.example
|-- .gitignore
|-- README.md
```

Catatan: - File upload dan log runtime jangan otomatis masuk
repository. - `.env` tidak boleh di-commit. - Folder storage lokal harus
memiliki aturan nama file dan validasi path. - Jangan membuat semua file
sekaligus sebelum desain final disetujui.

------------------------------------------------------------------------

# 15. Keamanan minimum

Soal meminta perhatian pada keamanan sistem dan penjelasan minimal tiga
risiko beserta mitigasinya.

Rencana mitigasi:

  -----------------------------------------------------------------------
  Risiko                              Mitigasi
  ----------------------------------- -----------------------------------
  Password bocor                      Simpan password dalam bentuk hash
                                      menggunakan algoritma password
                                      hashing yang sesuai

  Pengguna mengakses transaksi        Periksa kepemilikan data di backend
  pengguna lain                       untuk setiap operasi

  File upload berbahaya/tidak sesuai  Validasi ekstensi, MIME type,
                                      ukuran, dan isi file; jangan
                                      percaya nama file dari pengguna

  SQL injection                       Gunakan ORM/parameterized query

  Secret/API key bocor                Simpan pada environment variable
                                      dan abaikan `.env` di Git

  CORS terlalu terbuka                Batasi origin sesuai alamat
                                      frontend

  Informasi sensitif masuk log        Jangan catat password, token, atau
                                      secret

  Error membocorkan detail internal   Berikan pesan aman kepada pengguna
                                      dan simpan detail teknis secara
                                      terkontrol
  -----------------------------------------------------------------------

Untuk lingkup tugas, terapkan kontrol minimum yang dapat diuji dan
dijelaskan. Jangan mengklaim sistem telah aman sepenuhnya.

------------------------------------------------------------------------

# 16. Testing dan kriteria penerimaan

## 16.1 Backend

Gunakan Pytest untuk: - Unit test aturan bisnis. - Validasi Pydantic. -
CRUD repository. - Service pemrosesan struk. - Custom exception. -
SOLID/interface. - Audit log. - AI evaluator. - Retry/fallback. -
Endpoint API. - Kepemilikan data.

## 16.2 Frontend

Gunakan Vitest atau Jest jika memungkinkan untuk: - Komponen form. -
Validasi tampilan. - Loading/error state. - Rendering data transaksi. -
Integrasi service API dasar.

## 16.3 Database

Uji: - Insert. - Select. - Update. - Delete. - Foreign key. - Data tidak
ditemukan. - Data tidak valid. - Relasi transaksi dan item. - Pembatasan
data berdasarkan pengguna.

## 16.4 WebSocket

Uji minimal dua klien: - Klien pertama terhubung. - Klien kedua
terhubung. - Online count berubah. - Salah satu klien terputus. - Online
count berkurang. - Server mengirim push tiap lima detik. - Semua klien
menerima event. - Timestamp dan status koneksi tampil.

## 16.5 CSR/SSR

Uji kedua halaman dengan data sebanding: - Kondisi Fast 3G. - FCP. -
LCP. - Performance Score. - Screenshot. - Analisis hasil.

## 16.6 Kriteria penerimaan proyek

Proyek dapat dianggap siap didemonstrasikan apabila: 1. Aplikasi dapat
dijalankan secara lokal dengan instruksi README. 2. Pengguna dapat
mengunggah foto struk. 3. OCR/AI atau mock pipeline menghasilkan
struktur data. 4. Pengguna dapat memeriksa dan mengoreksi hasil. 5.
Transaksi dapat disimpan dan menjalankan CRUD. 6. Dashboard dan laporan
mengambil data dari database. 7. Audit log bekerja dan tersimpan
permanen. 8. Implementasi lima prinsip SOLID dapat ditunjukkan. 9. Retry
dan fallback lulus empat skenario. 10. WebSocket lulus pengujian dua
klien dan server push lima detik. 11. CSR dan SSR tersedia serta diukur
dengan Lighthouse. 12. Dokumentasi dan bukti pengujian tersedia. 13.
Mahasiswa memahami kode yang dibuat.

------------------------------------------------------------------------

# 17. CI/CD dan deployment

## 17.1 GitHub Actions

Pipeline minimum: 1. Checkout source code. 2. Menyiapkan environment. 3.
Menjalankan linting atau pemeriksaan kode. 4. Menjalankan unit test. 5.
Menjalankan build frontend. 6. Memberikan status berhasil/gagal.

CI harus dapat berjalan tanpa membocorkan secret. Gunakan mock/test
configuration jika provider eksternal tidak tersedia.

## 17.2 Deployment

Deployment bersifat anjuran dalam soal. Prioritas pertama adalah
aplikasi dapat dijalankan secara lokal dan didemonstrasikan.

Jika waktu dan fasilitas memungkinkan, pertimbangkan hosting frontend,
backend, database, dan WebSocket. Jangan menambahkan biaya layanan tanpa
persetujuan pengguna.

------------------------------------------------------------------------

# 18. Dokumentasi yang harus dihasilkan

Dokumen proyek minimal:

1.  `PRD.md`
    -   Nama aplikasi.
    -   Latar belakang.
    -   Permasalahan.
    -   Tujuan.
    -   Target pengguna.
    -   Functional requirements.
    -   Non-functional requirements.
    -   Ruang lingkup dan batasan.
2.  `USE-CASE.md`
    -   Aktor.
    -   Use case.
    -   Deskripsi skenario utama.
3.  `ARCHITECTURE.md`
    -   Diagram arsitektur.
    -   Deskripsi komponen.
    -   Alur data.
4.  `ERD.md` atau diagram ERD
    -   Entitas.
    -   Atribut.
    -   PK/FK.
    -   Relasi.
5.  `CLASS-DIAGRAM.md` atau diagram kelas
    -   Kelas.
    -   Atribut.
    -   Method.
    -   Interface.
    -   Relasi.
    -   Penerapan SOLID.
6.  `API-DOCUMENTATION.md`
    -   Method.
    -   Endpoint.
    -   Request.
    -   Response.
    -   Status code.
    -   Validasi dan error.
7.  `TEST-PLAN.md`
    -   Skenario pengujian.
    -   Expected result.
    -   Actual result.
    -   Bukti/screenshot.
8.  `README.md`
    -   Deskripsi.
    -   Teknologi.
    -   Persyaratan.
    -   Cara instalasi.
    -   Konfigurasi environment.
    -   Cara menjalankan backend, frontend, WebSocket, dan database.
    -   Cara menjalankan test.

------------------------------------------------------------------------

# 19. Rencana pengerjaan bertahap

AI harus mengikuti urutan berikut dan menunggu persetujuan pengguna pada
akhir setiap fase.

## Fase 0 --- Memahami dan memfinalisasi perencanaan

Hasil: - Ringkasan konsep. - Judul final. - Ruang lingkup. - Fitur wajib
dan tambahan. - Keputusan teknologi. - Daftar risiko dan asumsi.

Belum ada coding.

## Fase 1 --- Analisis kebutuhan

Hasil: - PRD final. - Aktor. - Functional requirements. - Non-functional
requirements. - Use case. - Alur proses bisnis. - Acceptance criteria.

Belum ada coding.

## Fase 2 --- Desain sistem

Hasil: - Diagram arsitektur. - Diagram alur upload struk. - Sequence
diagram. - Class diagram. - ERD. - Desain endpoint API. - Desain event
WebSocket.

Belum ada coding.

## Fase 3 --- Perencanaan struktur dan lingkungan

Hasil: - Struktur folder final. - Daftar dependency. - Rancangan
environment variable. - Rencana Git branch/commit. - Rencana
migration. - Rencana testing.

Implementasi baru boleh dimulai jika pengguna menyetujuinya.

## Fase 4 --- Fondasi backend

Target: - Konfigurasi FastAPI. - Layered architecture. - Database
connection. - Model dan migration. - Audit log. - SOLID. - Error
handling.

## Fase 5 --- API dan proses struk

Target: - Authentication. - Upload. - OCR adapter. - AI extraction
adapter. - Pydantic schema. - AI evaluator. - Retry/fallback. - Review
dan konfirmasi hasil. - CRUD transaksi.

## Fase 6 --- Frontend

Target: - Login. - Dashboard. - Upload struk. - Review hasil
ekstraksi. - Daftar/detail transaksi. - Form edit. - Laporan.

## Fase 7 --- WebSocket dan CSR/SSR

Target: - Node.js Socket.IO server. - Online monitoring. - Timestamp dan
riwayat pesan. - Push lima detik. - Halaman CSR. - Halaman SSR. -
Lighthouse.

## Fase 8 --- Pengujian dan finalisasi

Target: - Unit/integration test. - Pengujian semua materi. - GitHub
Actions. - Dokumentasi. - Screenshot bukti. - README. - Demonstrasi
lokal/deployment. - Persiapan Oral Code Defense.

------------------------------------------------------------------------

# 20. Strategi Oral Code Defense

Mahasiswa harus mampu menjelaskan dan mendemonstrasikan:

1.  Mengapa menggunakan `namedtuple`, `Counter`, `defaultdict`, dan
    `set`.
2.  Bagaimana lima prinsip SOLID diterapkan.
3.  Mengapa menggunakan interface dan dependency injection.
4.  Bagaimana branch, commit, merge, dan tag dilakukan.
5.  Perbedaan presentation, business logic, dan data access.
6.  Bagaimana database dirancang dan dihubungkan.
7.  Bagaimana FastAPI dan Pydantic melakukan validasi.
8.  Bagaimana AI Evaluator menghasilkan dan memvalidasi data.
9.  Bagaimana retry dan fallback bekerja.
10. Bagaimana WebSocket memperbarui informasi real-time.
11. Perbedaan CSR dan SSR.
12. Fungsi FCP dan LCP.

AI harus membantu mahasiswa memahami konsep dan kode, bukan hanya
menghasilkan kode yang tidak dipahami. Setiap modul sebaiknya disertai
penjelasan singkat dan contoh pertanyaan oral defense.

------------------------------------------------------------------------

# 21. Daftar keputusan yang masih perlu dikonfirmasi

Jangan menganggap semua keputusan ini sudah final. Bantu pengguna
memilih berdasarkan kemudahan implementasi, kecocokan tugas, dan
kemampuan komputer/lingkungan yang tersedia.

1.  Apakah judul proyek yang disarankan disetujui?
2.  Apakah frontend akan menggunakan Next.js + TypeScript?
3.  Apakah database menggunakan PostgreSQL?
4.  Apakah WebSocket menggunakan Node.js + Socket.IO?
5.  OCR lokal menggunakan Tesseract atau opsi lain?
6.  Model AI extractor akan menggunakan layanan eksternal, model lokal,
    atau mock untuk tahap awal?
7.  Apakah autentikasi dibuat untuk satu atau beberapa akun pengguna?
8.  Apakah ekspor PDF/CSV perlu dimasukkan sebagai fitur tambahan?
9.  Apakah proyek dikerjakan pada Windows dengan VS Code?
10. Apakah deployment akan dilakukan atau demonstrasi lokal saja?

Jangan menanyakan seluruh pertanyaan sekaligus jika membuat pengguna
kewalahan. Prioritaskan keputusan yang memengaruhi arsitektur.

------------------------------------------------------------------------

# 22. Acuan tugas kuliah

Dokumen ini disusun berdasarkan file tugas **SOAL FP PEMLAN.pdf** yang
diberikan pengguna.

Ketentuan penting yang harus tetap dipenuhi: - Aplikasi web
terintegrasi. - Python dan JavaScript wajib digunakan. - Database
relasional wajib digunakan. - Sepuluh materi praktikum wajib
diimplementasikan. - Frontend dan backend terintegrasi. - CRUD,
validasi, error handling, dokumentasi, testing, dan Git wajib. -
Aplikasi harus dapat dijalankan dan didemonstrasikan. - Mahasiswa harus
memahami kode untuk Oral Code Defense. - PRD, Use Case Diagram, Class
Diagram, ERD, dan API Documentation wajib disiapkan. - Unit testing dan
GitHub Actions wajib sesuai ketentuan. - Deployment dianjurkan;
demonstrasi lokal diperbolehkan jika deployment tidak memungkinkan.

Jika ada perbedaan antara dokumen brief ini dan instruksi resmi dosen
yang lebih baru, konfirmasikan kepada pengguna dan utamakan instruksi
resmi terbaru.

------------------------------------------------------------------------

# 23. Instruksi penutup untuk AI assistant

Perlakukan StrukIn sebagai proyek akademik yang harus diselesaikan
secara bertahap.

**Prioritas utama:** 1. Memenuhi semua ketentuan tugas. 2. Menjaga ruang
lingkup tetap realistis. 3. Membuat sistem yang benar-benar dapat
dijalankan dan diuji. 4. Memastikan mahasiswa memahami setiap bagian. 5.
Menyiapkan dokumentasi dan bukti yang diperlukan.

Mulailah dengan **Fase 0 --- memahami dan memfinalisasi perencanaan**.
Berikan ringkasan pemahaman dan hal-hal yang perlu dikonfirmasi. Jangan
mulai coding sampai pengguna secara eksplisit menyetujui perpindahan ke
tahap implementasi.

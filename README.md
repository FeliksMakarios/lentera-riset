# Lentera Riset

Pemantau riset NLP untuk **bahasa berdaya sumber rendah, bahasa daerah Indonesia, dan bahasa Austronesia lainnya**. Setiap hari, situs ini mengambil makalah baru dari arXiv, ACL Anthology, dan OpenAlex (jurnal seperti IEEE), mengurutkannya menurut relevansi dan keramaian, lalu membuat ringkasan dalam **bahasa Inggris dan bahasa Indonesia**. Pembaca bisa beralih bahasa ringkasan dengan satu tombol.

Terinspirasi oleh [Emergent Mind](https://www.emergentmind.com/), tetapi seluruhnya memakai layanan gratis.

Situs: <https://feliksmakarios.github.io/lentera-riset/>

## Fitur

- Pengambilan makalah harian dari tiga sumber:
  - **arXiv** (cs.CL, cs.AI, cs.LG, cs.SD, eess.AS), lewat umpan RSS harian dan API pencarian per topik.
  - **ACL Anthology**, lewat data XML terbuka di GitHub ([acl-org/acl-anthology](https://github.com/acl-org/acl-anthology)). Volume prosiding yang baru masuk diperiksa setiap hari.
  - **OpenAlex**, untuk jurnal dan konferensi lain (misalnya IEEE Transactions). Perlu kunci API gratis.
- Makalah yang sama dari beberapa sumber (misalnya versi arXiv dan versi ACL) digabung menjadi satu.
- Skor relevansi per topik: bahasa Indonesia dan daerah, Austronesia lainnya, Asia Tenggara, berdaya sumber rendah, serta multibahasa.
- Sinyal keramaian dari Hugging Face Papers, Hacker News, GitHub, dan jumlah sitasi Semantic Scholar.
- Ringkasan dwibahasa dari Gemini yang **membaca isi lengkap makalah** (PDF akses terbuka), dengan enam bagian: latar belakang masalah, penelitian terkait, kontribusi dan kebaruan, metode, hasil dan pembahasan, serta penelitian selanjutnya. Jika PDF tidak tersedia, teks lengkapnya dicari di [CORE](https://core.ac.uk) (jika `CORE_API_KEY` diisi); jika tetap tidak ada, ringkasan dibuat dari abstrak. Setiap bagian tertutup di awal dan menampilkan satu baris cuplikan; pembaca membuka bagian yang ingin dibaca, atau semuanya sekaligus. Tombol **ID | EN** di kepala halaman (dan **Indonesia | English** di halaman makalah) memilih bahasa ringkasan dan TL;DR di seluruh situs, termasuk kartu di Beranda dan hasil pencarian, dan pilihannya diingat peramban.
- TL;DR dua kalimat dari abstrak di bawah nama penulis, mirip TL;DR Semantic Scholar.
- Istilah teknis yang lazim dipertahankan dalam bahasa Inggris dan dicetak miring, disertai glosarium berbahasa Indonesia.
- **Tampilan** dengan bilah samping di kiri (bisa diciutkan menjadi ikon saja; di ponsel menjadi laci dari kiri), kolom cari besar berbentuk pil dengan contoh pertanyaan yang bergantian, dan pilihan tema otomatis, terang, atau gelap. Warnanya memakai palet "Lentera malam" dengan pola 60-30-10: krem hangat sebagai latar, biru tinta untuk bilah samping, judul, dan label, serta amber hanya untuk tombol utama dan penanda yang perlu menarik perhatian. Semua token warna ada di bagian atas `static/style.css`.
- **Beranda** dengan dua tab: "Sedang ramai" (10 makalah teramai) dan "Terbaru" (7 makalah per halaman). Keduanya diperbarui setiap hari, ditambah menu **Topik** untuk langsung membuka makalah per topik. Setiap kartu punya tombol **Kutip**, **Bagikan**, dan (jika Worker aktif) **Tanya makalah**. Di atasnya tampil tanggal pembaruan, jumlah makalah baru, jumlah makalah, dan jumlah bahasa. Makalah yang masuk pada pembaruan terakhir diberi label **Baru**.
- **Kolom pencarian berdasarkan makna** di bagian atas setiap halaman, seperti di Hugging Face dan Semantic Scholar. Pertanyaan dalam bahasa Indonesia atau Inggris dicocokkan dengan makalah berdasarkan kedekatan makna, bukan hanya kesamaan kata. Hasilnya bisa disaring menurut rentang waktu, topik, dan bahasa. Jika Worker pencarian belum aktif, hasil memakai kecocokan kata kunci.
- **Halaman Makalah** bergaya halaman Models di Hugging Face: panel kiri berisi saringan **Tugas** (misalnya terjemahan mesin, pengenalan ucapan, analisis sentimen), **Topik**, dan **Bahasa**, masing-masing dengan kolom untuk mencari pilihan. Bahasa dikenali dari judul dan abstrak serta dari daftar bahasa yang dikaji menurut ringkasan Gemini; tugas dikenali dari kata kunci di `[[tasks]]`. Nama bahasa dari Gemini diseragamkan lebih dulu (misalnya "Uighur" dan "Uyghur", atau "Farsi" dan "Persian", menjadi satu) dan ditampilkan dalam bahasa Indonesia ("Bahasa Spanyol"), lewat `lentera/language_names.py`. Di ponsel, saringan dibuka lewat tombol **Saring**.
- **Makalah serupa** di setiap halaman makalah, berdasarkan kedekatan makna judul dan abstrak.
- **Tanya makalah ini**: kotak tanya jawab di setiap halaman makalah. Pengunjung bisa bertanya dalam bahasa Indonesia atau Inggris (misalnya "Data apa yang dipakai?"), dan Gemini menjawab berdasarkan isi lengkap makalah (PDF akses terbuka), atau abstrak dan ringkasan jika PDF tidak tersedia. Percakapan bisa berlanjut dengan pertanyaan susulan. Di layar lebar, panelnya menempel di sisi kanan dan tetap terlihat saat halaman digulir; lebarnya bisa diatur dengan menarik tepi kiri panel, dan panel bisa ditutup. Di ponsel, panel dibuka lewat tombol mengambang. Ada kartu saran pertanyaan, ikon **Tanyakan bagian ini** di setiap bagian ringkasan, dan teks di halaman bisa dipilih lalu dikutip dalam pertanyaan.
- **Kutip** di setiap halaman makalah: sitasi APA dan BibTeX yang bisa disalin, plus tombol **Salin tautan**. Halaman makalah juga memuat meta `citation_*` (dibaca Zotero dan pengelola pustaka lain) dan data terstruktur `ScholarlyArticle`.
- Nama venue yang panjang disingkat di kartu dan daftar (misalnya "LREC 2026" atau "Findings EMNLP 2026"); nama lengkapnya tetap ada di halaman makalah. Judul yang seluruhnya huruf kapital ditampilkan dengan huruf kapital di awal kata.
- Umpan RSS di `feed.xml`, peta situs di `sitemap.xml`, dan halaman 404 sendiri.

## Cara kerja

```
arXiv, ACL Anthology, OpenAlex ──► penilaian relevansi ──► sinyal keramaian ──► PDF + ringkasan Gemini ──► vektor makna ──► data/ ──► situs statis
                                    (config/topics.toml)   (HF, HN, GitHub, S2)   (Inggris + Indonesia)      (embedding Gemini)           (GitHub Pages)

Pengunjung ──► halaman Cari ──► Cloudflare Worker ──► embedding Gemini untuk pertanyaan ──► dibandingkan dengan vektor makalah di peramban
Pengunjung ──► Tanya makalah ini ──► Cloudflare Worker ──► qa/<id>.json + PDF makalah ──► jawaban Gemini
```

Semuanya berjalan di GitHub Actions setiap hari, dengan dua jadwal: pukul 05.17 WIB (22.17 UTC) dan jadwal cadangan pukul 01.17 WIB (18.17 UTC). Menit selain 0 dipilih karena awal jam adalah waktu tersibuk GitHub. GitHub sering menunda run terjadwal hingga beberapa jam, bahkan kadang melewatkannya, jadi jadwal kedua menjaga data tetap diperbarui setiap hari. Menjalankan pembaruan dua kali aman karena makalah yang sudah ada tidak diambil atau diringkas ulang. Data disimpan di `data/papers.json` dan `data/embeddings.json` di dalam repositori, jadi tidak perlu basis data. Makalah yang sudah diringkas tidak diringkas ulang, kecuali abstraknya berubah. Begitu pula vektornya.

Data untuk peramban dipecah supaya halaman tetap ringan: `catalog.json` hanya berisi metadata untuk saringan (dipakai halaman Makalah), `texts.json` berisi TL;DR untuk kartu (dimuat tab Terbaru dan halaman Cari), dan `search-index.json` berisi vektor makna.

Pencarian semantik bekerja begini: setiap makalah diubah menjadi vektor makna (embedding) dari judul dan abstraknya saat alur kerja harian berjalan. Saat pengunjung mencari, pertanyaannya diubah menjadi vektor oleh Cloudflare Worker kecil dengan model yang sama, lalu peramban mengurutkan makalah menurut kemiripan kosinus. Kunci Gemini hanya tersimpan di Worker, tidak pernah dikirim ke peramban.

Tanya jawab bekerja begini: pertanyaan dikirim ke `POST /ask` di Worker yang sama. Worker mengambil keterangan makalah (judul, abstrak, ringkasan, alamat PDF) dari `qa/<id>.json` di situs, bukan dari peramban, jadi Worker hanya menjawab tentang makalah yang ada di Lentera Riset. PDF makalah diunggah ke Gemini Files API (disimpan Google selama 48 jam), lalu Gemini diminta menjawab hanya dari isi makalah. Alamat berkas PDF itu dikembalikan ke peramban, jadi pertanyaan susulan tidak perlu mengunggah ulang PDF-nya.

## Penyiapan (sekali saja)

1. **Buat kunci API Gemini** gratis di <https://aistudio.google.com/apikey>.
2. Di repositori ini, buka **Settings > Secrets and variables > Actions > New repository secret**. Isi nama `GEMINI_API_KEY` dan tempel kuncinya.
3. Buka **Settings > Pages**, lalu pada bagian **Build and deployment > Source** pilih **GitHub Actions**.
4. Buka tab **Actions**, pilih alur kerja **Perbarui data dan terbitkan situs**, lalu klik **Run workflow** untuk menjalankan pertama kali.

Tanpa `GEMINI_API_KEY`, situs tetap berjalan dan menampilkan abstrak asli tanpa ringkasan.

5. **Opsional, untuk jumlah sitasi yang lebih andal:** minta kunci API Semantic Scholar gratis lewat <https://www.semanticscholar.org/product/api#api-key-form>, lalu simpan sebagai secret `SEMANTIC_SCHOLAR_API_KEY`. Tanpa kunci, permintaan memakai jatah bersama yang kadang ditolak saat ramai.
6. **Opsional, untuk jurnal seperti IEEE:** buat kunci API OpenAlex gratis di <https://openalex.org/settings/api>, lalu simpan sebagai secret `OPENALEX_API_KEY`. Tanpa kunci ini, sumber OpenAlex dilewati dan situs tetap berjalan dengan arXiv dan ACL Anthology.
7. **Opsional, untuk ringkasan dari isi lengkap jurnal tanpa PDF:** daftar kunci API CORE gratis di <https://core.ac.uk/services/api>, lalu simpan sebagai secret `CORE_API_KEY`. Teks lengkap hanya dikirim ke Gemini untuk diringkas, tidak disimpan di repositori. Ringkasan lama yang dibuat dari abstrak diperiksa ulang setiap 14 hari dan dibuat ulang jika CORE sudah punya isi lengkapnya. Batasnya diatur di bagian `[core]` pada `config/topics.toml`. Tanpa kunci ini, langkah CORE dilewati.

### Pencarian semantik (Cloudflare Worker)

Vektor makalah dibuat otomatis oleh alur kerja harian memakai `GEMINI_API_KEY`. Supaya pertanyaan pengunjung juga bisa diubah menjadi vektor, terbitkan Worker di `worker/` sekali saja:

1. Buat akun Cloudflare gratis di <https://dash.cloudflare.com/sign-up>, lalu buka menu **Workers & Pages** sekali. Langkah ini menyiapkan subdomain `workers.dev` untuk akun Anda.
2. Buka **My Profile > API Tokens > Create Token**, pilih templat **Edit Cloudflare Workers**, lalu buat tokennya. Simpan token sebagai secret repositori `CLOUDFLARE_API_TOKEN`.
3. Salin **Account ID** (ada di kolom kanan halaman **Workers & Pages**, atau di alamat dasbor setelah `dash.cloudflare.com/`). Simpan sebagai secret repositori `CLOUDFLARE_ACCOUNT_ID`.
4. Di tab **Actions**, jalankan **Terbitkan Worker pencarian semantik**. Ringkasan hasilnya menampilkan alamat Worker, misalnya `https://lentera-riset.nama-anda.workers.dev`. `GEMINI_API_KEY` ikut disimpan sebagai secret Worker secara otomatis.
5. Buka **Settings > Secrets and variables > Actions**, tab **Variables**, lalu buat variabel `WORKER_URL` berisi alamat tadi.
6. Jalankan **Perbarui data dan terbitkan situs**. Halaman **Cari** kini memakai pencarian semantik, dan setiap halaman makalah punya kotak **Tanya makalah ini**.

Tanpa langkah ini, halaman Cari tetap berjalan dengan kecocokan kata kunci (istilah Indonesia seperti "terjemahan mesin" atau "bahasa Jawa" dicocokkan juga dengan padanan Inggrisnya, nama bahasa, dan nama tugas), daftar makalah serupa tetap muncul, dan kotak tanya jawab tidak ditampilkan.

**Opsional, untuk menjaga kuota ringkasan harian:** buat kunci Gemini kedua (sebaiknya dari proyek Google yang berbeda) dan simpan sebagai secret repositori `WORKER_GEMINI_API_KEY`, lalu jalankan ulang **Terbitkan Worker pencarian semantik**. Worker akan memakai kunci itu, sehingga pemakaian pengunjung tidak mengurangi kuota alur kerja harian. Tanpa secret itu, Worker memakai `GEMINI_API_KEY`.

Selain batas per IP, Worker punya **batas harian untuk semua pengunjung**: `ASK_DAILY_LIMIT` (bawaan 300 pertanyaan) dan `EMBED_DAILY_LIMIT` (bawaan 3.000 pencarian) di `worker/wrangler.toml`, dihitung per hari UTC dengan Durable Object (tersedia di paket gratis Cloudflare). Setelah batas tercapai, Worker menolak dengan kode 429 sampai hari berganti, dan halaman Cari beralih ke kecocokan kata kunci.

Model tanya jawab diatur di `ASK_MODELS` pada `worker/wrangler.toml` (dicoba berurutan jika model sebelumnya sibuk atau kuotanya habis). Alamat situs tempat Worker mengambil `qa/<id>.json` diatur di `SITE_URL`.

## Memperluas cakupan

Semua topik dan kata kunci ada di [`config/topics.toml`](config/topics.toml). Untuk menambah topik baru (misalnya bahasa Papua, atau seluruh NLP), tambahkan blok `[[topics]]` baru. Kode tidak perlu diubah.

- `weight`: seberapa besar satu kata kunci menambah skor.
- `query = false`: kata kunci hanya dipakai untuk penilaian, tidak untuk mencari di arXiv. Cocok untuk kata yang terlalu umum seperti "multilingual".
- `min_relevance` di bagian `[ranking]`: ambang minimum agar makalah disimpan.

Daftar tugas untuk saringan di halaman Makalah ada di blok `[[tasks]]`, dan daftar bahasa ada di blok `[[languages]]` pada berkas yang sama. Setiap bahasa punya `aliases`, yaitu nama-nama yang dicari di judul dan abstrak. Bahasa lain yang dicatat Gemini sebagai bahasa yang dikaji otomatis menjadi pilihan saringan jika muncul di minimal lima makalah (`auto_language_min_papers` di bagian `[search]`). Ejaan lain dan nama Indonesianya diatur di `lentera/language_names.py`.

### Menambahkan makalah secara manual

Makalah yang tidak tertangkap otomatis (misalnya makalah lama, makalah di luar kata kunci topik, atau makalah di SSRN) bisa ditambahkan di [`config/manual.toml`](config/manual.toml). Cukup tulis satu pengenal per makalah:

```toml
[[papers]]
arxiv = "2506.21563"           # ID arXiv

[[papers]]
acl = "2025.acl-long.1377"     # ID ACL Anthology

[[papers]]
doi = "10.2139/ssrn.6400298"   # DOI, diambil lewat OpenAlex

[[papers]]
title = "Judul lengkap makalah" # dicari lewat OpenAlex jika tidak ada ID
```

Pada jalankan harian berikutnya (atau jalankan **Perbarui data dan terbitkan situs** secara manual), metadatanya diambil, makalahnya diringkas lebih dulu daripada makalah lain, dan diberi vektor makna. Makalah pilihan selalu tampil di situs dan diberi keterangan "Pilihan pengelola" di halamannya. Entri yang gagal diambil dicoba lagi pada jalankan berikutnya dan dicatat di log.

## Menjalankan secara lokal

Hanya butuh Python 3.11 ke atas. Tidak ada pustaka tambahan.

```bash
python -m unittest discover -s tests -t .      # pengujian
node --test worker/index.test.mjs worker/ask.test.mjs   # pengujian Worker (Node 20 ke atas)
export GEMINI_API_KEY=...                      # opsional
python -m lentera update                       # ambil data (lihat --help untuk opsi)
python -m lentera build --out _site            # bangun situs
python -m http.server -d _site 8000            # buka http://localhost:8000
```

## Batasan kuota gratis

- **Gemini**: kuota harian terbatas, jadi maksimal 40 ringkasan baru per hari (bisa diatur di `[summaries]`). Pada versi gratis, Google boleh memakai data permintaan untuk meningkatkan layanannya. Yang dikirim hanya makalah akses terbuka yang memang sudah publik.
- **OpenAlex**: 100.000 kredit per hari dengan kunci gratis; satu pencarian memakai 10 kredit, dan situs ini hanya memakai beberapa pencarian per hari.
- **Embedding Gemini**: kuotanya terpisah dari kuota ringkasan. Makalah dikirim per 25 dengan jeda 20 detik. Pada jalankan pertama, sekitar 600 makalah membutuhkan kurang lebih 8 menit; selanjutnya hanya makalah baru.
- **Cloudflare Workers**: 100.000 permintaan per hari pada paket gratis. Worker membatasi 30 pencarian dan 6 pertanyaan per menit untuk setiap alamat IP, serta 3.000 pencarian dan 300 pertanyaan per hari untuk semua pengunjung, dan hanya melayani halaman Lentera Riset.
- **Tanya jawab** memakai kunci Gemini yang sama dengan ringkasan harian. Kuota harian Gemini dihitung per model, dan urutan model di `ASK_MODELS` sama dengan urutan model ringkasan, jadi jika pengunjung menghabiskan kuota satu model, alur kerja harian otomatis beralih ke model berikutnya. Setiap pertanyaan tentang makalah ber-PDF membawa seluruh isi makalah, jadi memakai lebih banyak token daripada ringkasan dari abstrak.
- **Makalah berbayar** (misalnya sebagian besar makalah IEEE) tidak punya PDF akses terbuka, jadi ringkasannya dibuat dari abstrak.
- **arXiv**: jeda minimal 3 detik antarpermintaan sudah diterapkan. Saat bebannya tinggi, API arXiv kadang menolak dengan kode 406. Sistem akan mencoba ulang beberapa kali, dan jika tetap ditolak, makalah hari itu tetap masuk lewat umpan RSS.
- **GitHub Actions dan Pages**: gratis tanpa batas untuk repositori publik.
- **X (Twitter)** tidak dipakai karena API-nya berbayar. **Reddit** belum dipakai karena mewajibkan OAuth.

## Rencana berikutnya

- Tanya jawab lintas makalah (misalnya "makalah mana saja yang membangun korpus bahasa Bali?"), memakai pencarian semantik untuk memilih makalah lalu Gemini untuk menjawab.
- Jawaban yang tampil bertahap (*streaming*) supaya pengunjung tidak menunggu jawaban utuh.

## Atribusi

Thank you to arXiv for use of its open access interoperability. Proyek ini tidak berafiliasi dengan arXiv, dan hak cipta setiap makalah tetap milik penulisnya.

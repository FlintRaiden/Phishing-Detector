# Phishing Guard: deteksi phishing dua lapis (X dan Gmail)

## Menjalankan (Windows)
    cd backend
    python -m venv .venv && .venv\Scripts\activate
    pip install -r requirements.txt
    jupyter nbconvert --to notebook --execute --inplace ../notebook/Phishing_Naive_Bayes_Model.ipynb
    copy .env.example .env        (isi ANTHROPIC_API_KEY)
    uvicorn app:app --port 8000

Ekstensi: buka edge://extensions (atau chrome://extensions), aktifkan Developer mode, Load unpacked, pilih folder `extension`.
Uji otomatis (dari folder utama): `python -m pytest tests`

## Arsitektur
Konten -> content.js -> FastAPI /analyze -> Layer 1 -> (jika dicurigai) LLM -> allow / warn / block

- Layer 1 URL: CategoricalNB atas 9 fitur URL.
- URL berupa alamat IP atau mengandung @ selalu ditandai, karena model meloloskannya.
- Layer 1 teks: aturan kata kunci (minimal 2 kategori).
- Layer 2: LLM. Block hanya bila risiko high.

## Keterbatasan (tulis di laporan)
- PhishingData.csv berisi 30 fitur situs yang sudah dikodekan, bukan teks. Tokenization dan TF-IDF
  tidak bisa dilakukan; model teks Naive Bayes butuh dataset teks berlabel.
- Hanya fitur dari URL yang dipakai saat real-time. Perbandingan skor ada di BAB 11 notebook.
- Model URL jauh lebih lemah daripada model 30 fitur (lihat BAB 11) dan sangat bergantung pada tanda "-" di domain.
- Encoding fitur diturunkan dari aturan dataset dengan penyederhanaan; data web saat ini bisa berbeda.
- Konten yang ditandai (termasuk isi email) dikirim ke API LLM. Pakai akun uji.
- Selector DOM X/Gmail bisa berubah sewaktu-waktu.

Cara uji ekstensi: lihat PENGUJIAN.md

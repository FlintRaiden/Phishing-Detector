# Tata Cara Pengujian Ekstensi (Windows, Edge/Chrome)

## 1. Siapkan backend
    cd backend
    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    jupyter nbconvert --to notebook --execute --inplace ../notebook/Phishing_Naive_Bayes_Model.ipynb
    copy .env.example .env      (boleh tanpa API key dulu)
    uvicorn app:app --port 8000

Cek http://127.0.0.1:8000/health menampilkan "ok": true. Biarkan terminal tetap terbuka.

## 2. Uji API
Buka http://127.0.0.1:8000/docs -> POST /analyze -> Try it out:

    {"text": "Segera verifikasi akun anda, masukkan OTP", "urls": ["http://192.0.2.1/login"]}

Harapan tanpa API key: "action": "warn".

## 3. Pasang ekstensi
edge://extensions atau chrome://extensions -> Developer mode -> Load unpacked -> pilih folder `extension`.
Klik ikon ekstensi: harus tertulis "Backend aktif". Muat ulang tab Gmail/X yang sudah terbuka.

## 4. Kasus uji (tanpa API key)
Gmail: kirim email berikut ke akun uji, lalu buka. X: pakai akun uji yang diproteksi.

| ID | Isi | Harapan |
|---|---|---|
| T1 | Halo, besok kuliah jam 8 ya | tanpa peringatan |
| T2 | Segera kirim OTP anda | banner kuning |
| T3 | Cek http://192.0.2.1/login | banner kuning, alasan URL |
| T4 | Kode sumber ada di https://github.com | tanpa peringatan |
| T5 | Selamat, anda dapat hadiah! | tanpa peringatan (baru 1 kategori aturan; celah yang diketahui) |
| T6 | Matikan backend, muat ulang | halaman normal |
| T7 | Nonaktifkan lewat popup, muat ulang | tidak ada banner |

## 5. Uji LLM
Isi ANTHROPIC_API_KEY di .env, restart uvicorn, popup harus "LLM siap".

| ID | Isi | Harapan |
|---|---|---|
| L1 | Akun anda diblokir. Segera login di http://192.0.2.1/login dan masukkan password | merah, konten disembunyikan, ada tombol "Tampilkan tetap" |
| L2 | Pengingat: jangan pernah bagikan OTP, segera lapor jika diminta | tanpa peringatan |

Keputusan LLM bisa bervariasi; catat hasil aktualnya.

## 6. Catat hasil
| ID | Harapan | Hasil aktual | Lulus/Gagal | Waktu respons |
|---|---|---|---|---|

Waktu respons: F12 di halaman tidak menampilkannya; buka halaman ekstensi -> "service worker" -> tab Network.

## Jika tidak muncul
- Cek terminal: ada "POST /analyze"? Jika tidak, muat ulang ekstensi lalu tab.
- Jika ada tetapi tanpa banner, lihat Console (F12): selector X/Gmail mungkin berubah.
- "LLM error" di terminal: cek API key, saldo, dan nama model.

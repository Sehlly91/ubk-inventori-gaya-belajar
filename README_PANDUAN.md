# Aplikasi Inventori Gaya Belajar UBK SMKTPB

## Kandungan
- `app.py`: aplikasi Streamlit.
- `requirements.txt`: senarai pustaka.
- `SUPABASE_SETUP.sql`: tambahan semakan struktur dan panduan keselamatan.

## Penting sebelum digunakan
Ini ialah starter application untuk ujian dan konfigurasi. Jangan kumpulkan data murid sebenar sehingga pihak sekolah meluluskan penggunaan, notis privasi, tempoh penyimpanan, akses pengguna dan proses pemadaman/backup.

Aplikasi menggunakan kunci `service_role` di bahagian server Streamlit sahaja untuk operasi pangkalan data. Jangan letakkan kunci ini dalam kod frontend, repositori awam, mesej atau tangkap layar. Simpan hanya dalam Streamlit Secrets.

## Konfigurasi Supabase
Dalam Supabase:
1. Buka Project Settings > API.
2. Salin Project URL.
3. Salin anon/public key.
4. Salin service_role/secret key dan simpan secara sulit.
5. Cipta akaun staf melalui Authentication > Users.
6. Salin UUID pengguna.
7. Masukkan rekod profil melalui SQL Editor, contoh:

INSERT INTO public.user_profiles (id, full_name, role)
VALUES ('UUID-PENGGUNA', 'Nama GBK', 'gbk');

Untuk pentadbir, gunakan role `pentadbir`. Akaun perlu diwujudkan oleh pentadbir yang diberi kuasa. Jangan berkongsi akaun.

## Streamlit Secrets
Buat fail `.streamlit/secrets.toml` untuk ujian tempatan (jangan commit fail ini):

[supabase]
url = "https://PROJECT-REF.supabase.co"
anon_key = "SUPABASE_ANON_KEY"
service_role_key = "SUPABASE_SERVICE_ROLE_KEY"

## Jalankan secara tempatan
1. Pasang Python 3.10 atau lebih baharu.
2. Buka terminal dalam folder projek.
3. Jalankan:
   pip install -r requirements.txt
   streamlit run app.py

## Terbitkan ke Streamlit Community Cloud
1. Simpan fail projek dalam repositori GitHub private.
2. Sambungkan Streamlit Community Cloud kepada repositori.
3. Pilih `app.py` sebagai main file.
4. Dalam App Settings > Secrets, masukkan kandungan secrets.toml.
5. Deploy dan uji dengan data rekaan sahaja terlebih dahulu.

## Keselamatan
- Jadual `inventori_responses` dan `user_profiles` kekal dengan RLS aktif.
- Jangan tambah polisi anon/public untuk membaca rekod murid.
- `service_role` memintas RLS; oleh itu ia hanya boleh berada pada server yang dikawal dan tidak boleh didedahkan kepada murid.
- Untuk produksi sekolah, tambah had kadar permintaan, perlindungan spam/CAPTCHA, audit log, polisi penyimpanan/pemadaman dan semakan keselamatan bebas.
- Uji akses akaun GBK dan pentadbir sebelum penggunaan sebenar.

## Nota instrumen
Soalan dalam starter ini ialah pernyataan yang disusun semula untuk prototaip VAK. Ia bukan pengesahan bahawa instrumen Scribd ialah instrumen piawai yang sah. Semak kebenaran penggunaan, sumber asal, kesahan dan kesesuaian instrumen sebelum pentadbiran rasmi.
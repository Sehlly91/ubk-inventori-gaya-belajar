-- Semakan tambahan: pastikan jadual inventori tidak mempunyai polisi anon/public.
-- Kekalkan RLS aktif pada kedua-dua jadual.
ALTER TABLE public.user_profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.inventori_responses ENABLE ROW LEVEL SECURITY;

-- Polisi baca profil sendiri untuk pengguna yang telah log masuk.
-- Jika polisi ini telah diwujudkan dalam langkah terdahulu, jangan jalankan
-- arahan CREATE POLICY yang sama sekali lagi.
-- CREATE POLICY "View own profile" ON public.user_profiles
-- FOR SELECT TO authenticated USING (auth.uid() = id);

-- Jangan cipta polisi SELECT untuk anon pada inventori_responses.
-- Aplikasi starter mengakses pangkalan data dari server Streamlit menggunakan
-- service_role key yang disimpan dalam Streamlit Secrets sahaja.
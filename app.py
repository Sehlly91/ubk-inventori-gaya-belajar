import os
from io import BytesIO
from datetime import datetime, timezone

import pandas as pd
import streamlit as st
from supabase import create_client, Client
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

st.set_page_config(page_title="Inventori Gaya Belajar | UBK SMKTPB", page_icon="📘", layout="wide")

QUESTIONS = [
    ("Auditori", "Saya lebih mudah memahami sesuatu apabila mendengar penerangan daripada guru."),
    ("Visual", "Saya lebih mudah memahami pelajaran apabila melihat gambar, carta atau rajah."),
    ("Visual", "Saya suka mencatat nota supaya dapat membaca dan mengulang kaji semula."),
    ("Kinestetik", "Saya lebih suka belajar melalui aktiviti amali dan pengalaman sendiri."),
    ("Auditori", "Saya mudah mengingati sesuatu apabila mendengar penerangan berulang kali."),
    ("Kinestetik", "Saya suka menghasilkan sesuatu menggunakan tangan semasa belajar."),
    ("Visual", "Saya mudah mengingati maklumat yang dipersembahkan dalam bentuk gambar."),
    ("Auditori", "Saya suka berbincang dengan rakan untuk memahami sesuatu topik."),
    ("Kinestetik", "Saya lebih mudah menghafal apabila menulis atau melakukan pergerakan."),
    ("Visual", "Saya lebih suka membaca arahan daripada hanya mendengar penerangan."),
    ("Auditori", "Saya mudah memahami sesuatu topik apabila guru menerangkannya secara lisan."),
    ("Kinestetik", "Saya lebih suka mencuba sendiri sesuatu aktiviti berbanding hanya melihat demonstrasi."),
    ("Auditori", "Saya suka membaca sesuatu maklumat dengan suara yang jelas."),
    ("Visual", "Saya mudah memahami maklumat melalui peta minda dan nota berwarna."),
    ("Kinestetik", "Saya suka menggunakan bahan maujud atau objek semasa mempelajari sesuatu."),
    ("Visual", "Saya dapat mengingati kedudukan dan rupa sesuatu maklumat yang pernah saya lihat."),
    ("Kinestetik", "Saya lebih mudah belajar apabila dapat bergerak dan terlibat secara aktif."),
    ("Auditori", "Saya dapat mengingati isi pelajaran melalui perbualan dan perbincangan."),
    ("Visual", "Saya suka menggunakan jadual, carta dan ilustrasi ketika mengulang kaji."),
    ("Kinestetik", "Saya lebih memahami sesuatu apabila dapat menyentuh, memegang atau mengendalikan bahan."),
    ("Auditori", "Saya suka mendengar rakaman suara atau penerangan untuk mengulang kaji."),
    ("Visual", "Saya lebih mudah mengingati sesuatu apabila membayangkan gambarnya dalam fikiran."),
    ("Kinestetik", "Saya suka belajar melalui permainan pendidikan dan aktiviti berkumpulan."),
    ("Auditori", "Saya lebih mudah mengikuti arahan yang diterangkan secara lisan."),
]

CLASSES = ["AURORA", "NOVA", "LUMINA", "COSMOS", "SPECTRA", "TIDAK BERKAITAN"]
FORMS = [f"TINGKATAN {i}" for i in range(1, 6)] + ["TIDAK BERKAITAN"]
SCALE = {"Sangat Benar": 5, "Benar": 3, "Kurang Benar": 1}
DESCRIPTIONS = {
    "Visual": "Cenderung memahami dan mengingati maklumat melalui penglihatan. Gambar, carta, rajah, warna dan nota bertulis boleh membantu pembelajaran.",
    "Auditori": "Cenderung memahami maklumat melalui pendengaran. Penerangan lisan, perbincangan, soal jawab dan bacaan kuat boleh membantu pembelajaran.",
    "Kinestetik": "Cenderung memahami maklumat melalui pengalaman dan penglibatan aktif. Aktiviti amali, simulasi, demonstrasi dan latihan praktikal boleh membantu pembelajaran.",
}
TIPS = {
    "Visual": ["Gunakan peta minda dan carta alir.", "Gunakan nota berwarna dan kata kunci.", "Bina jadual atau ringkasan bertulis.", "Gunakan gambar rajah untuk memahami konsep."],
    "Auditori": ["Bincang dan terangkan semula isi pelajaran.", "Baca nota dengan suara yang jelas.", "Belajar bersama rakan melalui soal jawab.", "Dengar penerangan atau rakaman pembelajaran."],
    "Kinestetik": ["Lakukan latihan dan aktiviti amali.", "Gunakan kad imbas dan bahan maujud.", "Belajar melalui simulasi dan demonstrasi.", "Bahagikan sesi belajar kepada aktiviti pendek."],
}

def clients():
    url = st.secrets["supabase"]["url"]
    anon = st.secrets["supabase"]["anon_key"]
    service = st.secrets["supabase"]["service_role_key"]
    return create_client(url, anon), create_client(url, service)

def score_answers(answers):
    scores = {"Visual": 0, "Auditori": 0, "Kinestetik": 0}
    for (category, _), answer in zip(QUESTIONS, answers):
        scores[category] += SCALE[answer]
    top = max(scores.values())
    dominant = [k for k, v in scores.items() if v == top]
    return scores, dominant

def make_pdf(record):
    buff = BytesIO()
    c = canvas.Canvas(buff, pagesize=A4)
    width, height = A4
    y = height - 55
    c.setFont("Helvetica-Bold", 16)
    c.drawString(48, y, "KEPUTUSAN INVENTORI GAYA BELAJAR")
    y -= 24
    c.setFont("Helvetica", 10)
    c.drawString(48, y, "UBK SMK Taman Perumahan Bedaun")
    y -= 32
    lines = [
        f"Nama: {record['student_name']}",
        f"Tingkatan: {record['tingkatan']}",
        f"Kelas: {record['kelas']}",
        f"Tarikh: {record.get('submitted_at', '')}",
        "",
        f"Visual: {record['visual_score']} / 40",
        f"Auditori: {record['auditori_score']} / 40",
        f"Kinestetik: {record['kinestetik_score']} / 40",
        f"Gaya dominan: {record['dominant_style']}",
        "",
        "Nota: Keputusan ini menggambarkan kecenderungan berdasarkan jawapan kendiri,",
        "bukan diagnosis atau label kekal. Murid boleh menggunakan gabungan strategi.",
    ]
    for line in lines:
        c.drawString(48, y, line)
        y -= 18
    c.setFont("Helvetica-Bold", 11)
    c.drawString(48, y - 8, "Interpretasi dan cadangan")
    y -= 30
    for style in record["dominant_style"].split(" + "):
        c.setFont("Helvetica-Bold", 10)
        c.drawString(48, y, style)
        y -= 16
        c.setFont("Helvetica", 9)
        for tip in TIPS[style]:
            c.drawString(58, y, "- " + tip)
            y -= 14
        y -= 8
    c.save()
    buff.seek(0)
    return buff

def show_result(name, form, kelas, scores, dominant):
    st.success("Jawapan berjaya diproses.")
    st.subheader("Keputusan Inventori")
    st.write(f"**Nama:** {name}  |  **Tingkatan:** {form}  |  **Kelas:** {kelas}")
    st.markdown("**Gaya belajar dominan:** " + " + ".join(dominant))
    cols = st.columns(3)
    for col, style in zip(cols, ["Visual", "Auditori", "Kinestetik"]):
        with col:
            st.metric(style, f"{scores[style]} / 40")
            st.progress(scores[style] / 40)
    for style in dominant:
        st.markdown(f"### {style}")
        st.write(DESCRIPTIONS[style])
        st.write("Cadangan:")
        for tip in TIPS[style]:
            st.write(f"- {tip}")
    st.info("Keputusan ini ialah gambaran kecenderungan berdasarkan jawapan kendiri, bukan diagnosis atau label kekal. Gabungan strategi pembelajaran boleh digunakan mengikut tugasan.")

def student_page(admin_db):
    st.header("Inventori Gaya Belajar")
    st.caption("UBK SMK Taman Perumahan Bedaun | Model VAK")
    st.write("Lengkapkan maklumat diri dan jawab semua 24 pernyataan. Tiada jawapan betul atau salah.")
    with st.form("student_inventory"):
        name = st.text_input("Nama Penuh", placeholder="Masukkan Nama Penuh")
        col1, col2 = st.columns(2)
        with col1:
            form = st.selectbox("Tingkatan", FORMS)
        with col2:
            kelas = st.selectbox("Kelas", CLASSES)
        st.markdown("### Arahan dan skala jawapan")
        st.write("Sangat Benar = 5 markah | Benar = 3 markah | Kurang Benar = 1 markah")
        answers = []
        for i, (category, question) in enumerate(QUESTIONS, 1):
            st.markdown(f"**{i}. {question}**")
            ans = st.radio(
                f"Jawapan bagi soalan {i}",
                list(SCALE.keys()),
                index=None,
                horizontal=True,
                key=f"q_{i}",
                label_visibility="collapsed",
            )
            answers.append(ans)
        submitted = st.form_submit_button("Hantar jawapan dan lihat keputusan", type="primary", use_container_width=True)
    if submitted:
        if not name.strip():
            st.error("Sila masukkan nama penuh.")
            return
        if any(a is None for a in answers):
            st.error("Sila jawab semua 24 soalan sebelum menghantar.")
            return
        scores, dominant = score_answers(answers)
        record = {
            "student_name": name.strip(),
            "tingkatan": form,
            "kelas": kelas,
            "answers": [SCALE[a] for a in answers],
            "visual_score": scores["Visual"],
            "auditori_score": scores["Auditori"],
            "kinestetik_score": scores["Kinestetik"],
            "dominant_style": " + ".join(dominant),
        }
        try:
            result = admin_db.table("inventori_responses").insert(record).execute()
            st.session_state["last_result"] = (name.strip(), form, kelas, scores, dominant, record)
            st.success("Rekod telah disimpan.")
        except Exception as e:
            st.error("Rekod tidak dapat disimpan. Sila maklumkan kepada pihak UBK.")
            st.caption("Butiran teknikal: " + str(e)[:300])
            return
    if "last_result" in st.session_state:
        name, form, kelas, scores, dominant, record = st.session_state["last_result"]
        show_result(name, form, kelas, scores, dominant)
        pdf_record = {
            **record,
            "submitted_at": datetime.now().strftime("%d/%m/%Y %H:%M"),
        }
        st.download_button("Muat turun keputusan PDF", data=make_pdf(pdf_record),
                           file_name="keputusan_inventori_gaya_belajar.pdf", mime="application/pdf")

def staff_page(auth_db, admin_db):
    st.header("Log masuk GBK / Pentadbir")
    if "staff_user" not in st.session_state:
        with st.form("staff_login"):
            email = st.text_input("E-mel")
            password = st.text_input("Kata laluan", type="password")
            login = st.form_submit_button("Log masuk", type="primary")
        if login:
            try:
                response = auth_db.auth.sign_in_with_password({"email": email, "password": password})
                user = response.user
                profile = admin_db.table("user_profiles").select("full_name, role").eq("id", user.id).single().execute()
                role = profile.data["role"]
                st.session_state["staff_user"] = {"id": user.id, "email": email, "name": profile.data["full_name"], "role": role}
                st.rerun()
            except Exception:
                st.error("Log masuk gagal atau akaun belum diberikan peranan. Sila semak dengan pentadbir sistem.")
        return

    staff = st.session_state["staff_user"]
    st.write(f"Selamat datang, **{staff['name']}** ({staff['role'].upper()})")
    if st.button("Log keluar"):
        try:
            auth_db.auth.sign_out()
        except Exception:
            pass
        del st.session_state["staff_user"]
        st.rerun()

    if staff["role"] not in ("gbk", "pentadbir"):
        st.error("Akses tidak dibenarkan.")
        return

    data = admin_db.table("inventori_responses").select("*").order("submitted_at", desc=True).execute().data or []
    df = pd.DataFrame(data)
    if df.empty:
        st.info("Belum ada rekod inventori.")
        return
    st.subheader("Dashboard keputusan")
    c1, c2, c3 = st.columns(3)
    c1.metric("Jumlah respons", len(df))
    c2.metric("Bilangan tingkatan", df["tingkatan"].nunique())
    c3.metric("Bilangan kelas", df["kelas"].nunique())
    st.subheader("Taburan gaya dominan")
    st.bar_chart(df["dominant_style"].value_counts())
    st.subheader("Analisis mengikut kelas")
    st.dataframe(df.groupby(["kelas", "dominant_style"]).size().rename("Bilangan").reset_index(), use_container_width=True)
    st.subheader("Rekod murid")
    search = st.text_input("Cari nama murid")
    view = df[df["student_name"].str.contains(search, case=False, na=False)] if search else df
    columns = ["student_name", "tingkatan", "kelas", "visual_score", "auditori_score", "kinestetik_score", "dominant_style", "submitted_at"]
    st.dataframe(view[columns], use_container_width=True, hide_index=True)
    st.download_button("Eksport semua rekod (CSV)", data=df[columns].to_csv(index=False).encode("utf-8-sig"),
                       file_name="laporan_inventori_gaya_belajar.csv", mime="text/csv")
    if staff["role"] == "pentadbir":
        st.caption("Akses pentadbir: dashboard dan eksport. Pengurusan akaun pengguna dibuat melalui Supabase Auth dan jadual user_profiles.")

def main():
    st.sidebar.title("UBK SMKTPB")
    page = st.sidebar.radio("Menu", ["Inventori Murid", "Log masuk GBK / Pentadbir"])
    try:
        auth_db, admin_db = clients()
    except Exception:
        st.error("Aplikasi belum disambungkan. Pentadbir perlu melengkapkan konfigurasi Secrets.")
        st.stop()
    if page == "Inventori Murid":
        student_page(admin_db)
    else:
        staff_page(auth_db, admin_db)

if __name__ == "__main__":
    main()
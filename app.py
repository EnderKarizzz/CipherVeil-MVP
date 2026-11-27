import streamlit as st
from io import BytesIO
from PIL import Image
from core.workflows import embed_pdf, extract_pdf

st.set_page_config(
    page_title="CipherVeil — Pengaman Dokumen PDF",
    page_icon="🔐",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Inisialisasi state
if "active_mode" not in st.session_state:
    st.session_state.active_mode = "embed"
if "stego_result" not in st.session_state:
    st.session_state.stego_result = None
if "pdf_result" not in st.session_state:
    st.session_state.pdf_result = None

is_embed = st.session_state.active_mode == "embed"

# Arah animasi geser
anim_blue = "slideFromLeftToRight" if is_embed else "slideFromRightToLeft"
anim_white = "fadeSlideFromRight" if is_embed else "fadeSlideFromLeft"

st.markdown(f"""
<style>
/* Sembunyikan sidebar & header bawaan */
[data-testid="stSidebar"], [data-testid="collapsedControl"], header[data-testid="stHeader"] {{
    display: none !important;
}}

/* Latar belakang utama #89A4CB */
.stApp {{
    background-color: #89A4CB !important;
}}

.block-container {{
    padding-top: 2rem !important;
    padding-bottom: 2.5rem !important;
    max-width: 1060px !important;
    margin: 0 auto !important;
}}

/* Header & Logo Putih */
.cv-brand {{
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 14px;
    margin-bottom: 1.6rem;
}}
.cv-brand-title {{
    color: #FFFFFF;
    font-size: 2.1rem;
    font-weight: 800;
    letter-spacing: -0.5px;
    margin: 0;
    line-height: 1.1;
}}
.cv-brand-sub {{
    color: #F0F5FC;
    font-size: 0.95rem;
    margin: 3px 0 0 0;
}}

/* Kotak Putih Utama yang Menyatu — Tinggi disamakan 680px */
div[data-testid="stHorizontalBlock"]:has(.cv-panel-white) {{
    background-color: #FFFFFF !important;
    border-radius: 28px !important;
    box-shadow: 0 22px 50px rgba(58, 59, 108, 0.28) !important;
    overflow: hidden !important;
    gap: 0 !important;
    min-height: 680px !important;
    align-items: stretch !important;
}}

/* Keyframes Animasi Geser Mulus */
@keyframes slideFromLeftToRight {{
    0% {{ transform: translateX(-100%); opacity: 0.85; }}
    100% {{ transform: translateX(0); opacity: 1; }}
}}
@keyframes slideFromRightToLeft {{
    0% {{ transform: translateX(100%); opacity: 0.85; }}
    100% {{ transform: translateX(0); opacity: 1; }}
}}
@keyframes fadeSlideFromRight {{
    0% {{ transform: translateX(24px); opacity: 0; }}
    100% {{ transform: translateX(0); opacity: 1; }}
}}
@keyframes fadeSlideFromLeft {{
    0% {{ transform: translateX(-24px); opacity: 0; }}
    100% {{ transform: translateX(0); opacity: 1; }}
}}

/* PANEL PUTIH (Form Aktif) — Tinggi disamakan 680px & konten tengah vertikal */
div[data-testid="stHorizontalBlock"]:has(.cv-panel-white) > div[data-testid="stColumn"]:has(.cv-panel-white) {{
    background-color: #FFFFFF !important;
    padding: 2.6rem 3rem !important;
    min-height: 680px !important;
    display: flex !important;
    flex-direction: column !important;
    justify-content: center !important;
    animation: {anim_white} 0.5s cubic-bezier(0.22, 1, 0.36, 1) forwards;
}}

div[data-testid="stHorizontalBlock"]:has(.cv-panel-white) > div[data-testid="stColumn"]:has(.cv-panel-white) > div {{
    flex: 1 !important;
    display: flex !important;
    flex-direction: column !important;
    justify-content: center !important;
}}

/* Ukuran & Warna Teks di Panel Putih */
div[data-testid="stColumn"]:has(.cv-panel-white) h3 {{
    color: #3A3B6C !important;
    font-size: 1.55rem !important;
    font-weight: 700 !important;
    margin-bottom: 1.1rem !important;
    padding-top: 0 !important;
}}
div[data-testid="stColumn"]:has(.cv-panel-white) label p {{
    color: #3A3B6C !important;
    font-size: 0.92rem !important;
    font-weight: 600 !important;
}}

/* Input & File Uploader di Panel Putih */
div[data-testid="stColumn"]:has(.cv-panel-white) [data-testid="stFileUploaderDropzone"] {{
    background-color: #F4F7FB !important;
    border: 1.5px dashed #89A4CB !important;
    border-radius: 12px !important;
    padding: 0.85rem 1rem !important;
}}
div[data-testid="stColumn"]:has(.cv-panel-white) .stTextInput input {{
    background-color: #F4F7FB !important;
    color: #3A3B6C !important;
    border: 1.5px solid #D5E0F0 !important;
    border-radius: 10px !important;
    font-size: 0.92rem !important;
    padding: 0.55rem 0.85rem !important;
}}

/* Tombol Aksi Utama di Panel Putih (Teks WAJIB Putih) */
div[data-testid="stColumn"]:has(.cv-panel-white) button[kind="primary"] {{
    background-color: #3A3B6C !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 0.7rem 1.4rem !important;
    margin-top: 0.6rem !important;
    min-height: 46px !important;
    transition: all 0.25s ease !important;
}}
div[data-testid="stColumn"]:has(.cv-panel-white) button[kind="primary"] p,
div[data-testid="stColumn"]:has(.cv-panel-white) button[kind="primary"] span {{
    color: #FFFFFF !important;
    font-size: 0.96rem !important;
    font-weight: 600 !important;
}}
div[data-testid="stColumn"]:has(.cv-panel-white) button[kind="primary"]:hover {{
    background-color: #2B2C54 !important;
    transform: translateY(-2px);
    box-shadow: 0 6px 16px rgba(58, 59, 108, 0.25);
}}

/* Tombol Unduh di Panel Putih */
div[data-testid="stColumn"]:has(.cv-panel-white) [data-testid="stDownloadButton"] button {{
    background-color: #EEF3FA !important;
    border: 1.5px solid #3A3B6C !important;
    border-radius: 12px !important;
    min-height: 44px !important;
}}
div[data-testid="stColumn"]:has(.cv-panel-white) [data-testid="stDownloadButton"] button p {{
    color: #3A3B6C !important;
    font-weight: 600 !important;
    font-size: 0.94rem !important;
}}

/* PANEL BIRU TUA (#3A3B6C) — Tinggi 680px & konten tengah atas-bawah */
div[data-testid="stHorizontalBlock"]:has(.cv-panel-white) > div[data-testid="stColumn"]:has(.cv-panel-blue) {{
    background-color: #3A3B6C !important;
    border-radius: 28px !important;
    padding: 3rem 3rem !important;
    min-height: 680px !important;
    display: flex !important;
    flex-direction: column !important;
    justify-content: center !important;
    z-index: 2;
    animation: {anim_blue} 0.5s cubic-bezier(0.22, 1, 0.36, 1) forwards;
}}

div[data-testid="stHorizontalBlock"]:has(.cv-panel-white) > div[data-testid="stColumn"]:has(.cv-panel-blue) > div,
div[data-testid="stHorizontalBlock"]:has(.cv-panel-white) > div[data-testid="stColumn"]:has(.cv-panel-blue) [data-testid="stVerticalBlock"] {{
    flex: 1 !important;
    height: 100% !important;
    display: flex !important;
    flex-direction: column !important;
    justify-content: center !important;
}}

/* Teks di Panel Biru Tua -> Putih (#FFFFFF) */
.cv-blue-content {{
    text-align: center;
    color: #FFFFFF !important;
    padding: 0 0.5rem;
    margin-bottom: 1.4rem;
}}
.cv-blue-content h2 {{
    color: #FFFFFF !important;
    font-weight: 700 !important;
    font-size: 1.7rem !important;
    line-height: 1.3 !important;
    margin-bottom: 1rem !important;
}}
.cv-blue-content p {{
    color: #E4ECF7 !important;
    font-size: 0.95rem !important;
    line-height: 1.7 !important;
    margin: 0 !important;
}}

/* Tombol Pindah Halaman di Panel Biru Tua */
div[data-testid="stColumn"]:has(.cv-panel-blue) .stButton button {{
    background-color: transparent !important;
    border: 2px solid #FFFFFF !important;
    border-radius: 999px !important;
    padding: 0.65rem 1.4rem !important;
    min-height: 46px !important;
    transition: all 0.25s ease !important;
}}
div[data-testid="stColumn"]:has(.cv-panel-blue) .stButton button p {{
    color: #FFFFFF !important;
    font-size: 0.94rem !important;
    font-weight: 600 !important;
    white-space: nowrap !important;
}}
div[data-testid="stColumn"]:has(.cv-panel-blue) .stButton button:hover {{
    background-color: #FFFFFF !important;
    transform: translateY(-2px);
}}
div[data-testid="stColumn"]:has(.cv-panel-blue) .stButton button:hover p {{
    color: #3A3B6C !important;
}}

/* Deskripsi Mode Dinamis */
.cv-mode-desc {{
    background-color: #F0F5FC;
    border-left: 4px solid #3A3B6C;
    border-radius: 8px;
    padding: 0.55rem 0.85rem;
    margin: -0.3rem 0 0.85rem 0;
    font-size: 0.84rem;
    color: #3A3B6C;
    line-height: 1.45;
}}

/* Kartu Tambahan di Bawah (Live Preview & Metrik Kapasitas) */
div[data-testid="stVerticalBlockBorderWrapper"]:has(.cv-preview-card) {{
    background-color: #FFFFFF !important;
    border: none !important;
    border-radius: 24px !important;
    padding: 1.6rem 2rem !important;
    margin-top: 1.5rem !important;
    box-shadow: 0 16px 36px rgba(58, 59, 108, 0.2) !important;
}}
div[data-testid="stVerticalBlockBorderWrapper"]:has(.cv-preview-card) h4 {{
    color: #3A3B6C !important;
    font-weight: 700 !important;
    margin-bottom: 0.8rem !important;
}}
div[data-testid="stVerticalBlockBorderWrapper"]:has(.cv-preview-card) [data-testid="stMetric"] {{
    background-color: #F4F7FB !important;
    border: 1px solid #DCE6F5 !important;
    border-radius: 14px !important;
    padding: 0.85rem 1rem !important;
}}
div[data-testid="stVerticalBlockBorderWrapper"]:has(.cv-preview-card) [data-testid="stMetricLabel"] p {{
    color: #5A627A !important;
    font-weight: 600 !important;
    font-size: 0.84rem !important;
}}
div[data-testid="stVerticalBlockBorderWrapper"]:has(.cv-preview-card) [data-testid="stMetricValue"] {{
    color: #3A3B6C !important;
    font-weight: 800 !important;
    font-size: 1.35rem !important;
}}
</style>
""", unsafe_allow_html=True)

# Logo SVG Gembok + Kunci Putih & Judul
st.markdown("""
<div class="cv-brand">
    <svg width="46" height="46" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
        <rect x="10" y="26" width="30" height="26" rx="5" stroke="#FFFFFF" stroke-width="4"/>
        <path d="M17 26V18C17 13.5817 20.5817 10 25 10C29.4183 10 33 13.5817 33 18V26" stroke="#FFFFFF" stroke-width="4" stroke-linecap="round"/>
        <circle cx="25" cy="39" r="3" fill="#FFFFFF"/>
        <circle cx="49" cy="24" r="6" stroke="#FFFFFF" stroke-width="3.5"/>
        <path d="M49 30V50M49 42H55M49 47H54" stroke="#FFFFFF" stroke-width="3.5" stroke-linecap="round"/>
    </svg>
    <div>
        <div class="cv-brand-title">CipherVeil</div>
        <div class="cv-brand-sub">Pengaman Dokumen PDF Berlapis — AES-256-GCM &amp; Steganografi LSB</div>
    </div>
</div>
""", unsafe_allow_html=True)

# Variabel untuk panel preview di bawah
pdf_file = None
cover_image = None
stego_image = None

# 2 Kolom Menyatu
col_left, col_right = st.columns(2, gap="small")

# ==========================================================
# KONDISI 1: EMBED AKTIF (Kiri: Putih | Kanan: Biru Tua)
# ==========================================================
if is_embed:
    with col_left:
        st.markdown('<div class="cv-panel-white"></div>', unsafe_allow_html=True)
        st.subheader("Sembunyikan PDF (Embed)")

        pdf_file = st.file_uploader("1. Pilih Dokumen PDF", type=["pdf"], key="emb_pdf")
        cover_image = st.file_uploader("2. Pilih Gambar Sampul", type=["png", "jpg", "jpeg", "bmp"], key="emb_img")

        mode_options = {
            1: "Mode 1: Sekuensial (Baseline)",
            2: "Mode 2: Acak Berbasis Kunci (AES-CTR)",
            3: "Mode 3: Adaptif Tepi (Sobel)"
        }
        mode_descriptions = {
            1: "<b>Mode 1 (Sekuensial):</b> Bit disisipkan berurutan dari awal gambar. Proses tercepat, cocok sebagai pembanding (baseline).",
            2: "<b>Mode 2 (Acak Berbasis Kunci):</b> Bit disebar acak ke seluruh piksel memakai keystream AES-CTR dari seed HKDF.",
            3: "<b>Mode 3 (Adaptif Tepi):</b> Bit diprioritaskan pada area bertekstur/tepi (filter Sobel) agar paling sulit dideteksi uji chi-square."
        }
        selected_mode = st.selectbox(
            "3. Mode Penempatan Bit",
            options=[1, 2, 3],
            format_func=lambda x: mode_options[x],
            index=2
        )
        # Deskripsi Mode Dinamis
        st.markdown(f'<div class="cv-mode-desc">{mode_descriptions[selected_mode]}</div>', unsafe_allow_html=True)

        password = st.text_input("4. Password Enkripsi", type="password", placeholder="Masukkan password...", key="emb_pass")

        if st.button("Enkripsi & Sisipkan PDF", type="primary", use_container_width=True):
            if pdf_file and cover_image and password:
                with st.spinner("Mengenkripsi & menyisipkan PDF..."):
                    try:
                        st.session_state.stego_result = embed_pdf(
                            pdf_file.getvalue(),
                            cover_image.getvalue(),
                            password,
                            mode=selected_mode
                        )
                        st.success("Berhasil! Gambar stego siap diunduh.")
                    except Exception as e:
                        st.session_state.stego_result = None
                        st.error(f"Gagal: {e}")
            else:
                st.warning("Lengkapi dokumen PDF, gambar sampul, dan password.")

        if st.session_state.stego_result:
            st.download_button(
                label="Unduh Gambar Stego (PNG)",
                data=st.session_state.stego_result,
                file_name="cipherveil_stego.png",
                mime="image/png",
                use_container_width=True
            )

    with col_right:
        st.markdown("""
        <div class="cv-panel-blue cv-blue-content">
            <h2>Sudah Punya Bahan untuk Diekstrak?</h2>
            <p>
                Jika Anda sudah memiliki gambar PNG hasil enkripsi CipherVeil dan ingin
                memulihkan dokumen PDF aslinya, silakan beralih ke halaman ekstraksi.
                Mode penempatan bit akan terbaca otomatis dari header gambar.
            </p>
        </div>
        """, unsafe_allow_html=True)

        _, btn_c, _ = st.columns([0.4, 3.2, 0.4])
        with btn_c:
            if st.button("Ke Halaman Ekstrak  →", use_container_width=True):
                st.session_state.active_mode = "extract"
                st.session_state.pdf_result = None
                st.rerun()

# ==========================================================
# KONDISI 2: EXTRACT AKTIF (Kiri: Biru Tua | Kanan: Putih)
# ==========================================================
else:
    with col_left:
        st.markdown("""
        <div class="cv-panel-blue cv-blue-content">
            <h2>Ingin Mengamankan Dokumen Baru?</h2>
            <p>
                Enkripsi dokumen PDF rahasia Anda menggunakan AES-256-GCM dan Argon2id,
                lalu sembunyikan di dalam gambar PNG dengan mode Sekuensial,
                Acak Berbasis Kunci, atau Adaptif Tepi Sobel.
            </p>
        </div>
        """, unsafe_allow_html=True)

        _, btn_c, _ = st.columns([0.4, 3.2, 0.4])
        with btn_c:
            if st.button("←  Ke Halaman Embed", use_container_width=True):
                st.session_state.active_mode = "embed"
                st.session_state.stego_result = None
                st.rerun()

    with col_right:
        st.markdown('<div class="cv-panel-white"></div>', unsafe_allow_html=True)
        st.subheader("Pulihkan PDF (Extract)")

        stego_image = st.file_uploader("1. Pilih Gambar Stego (Wajib PNG)", type=["png"], key="ext_img")
        ext_password = st.text_input("2. Password Dekripsi", type="password", placeholder="Masukkan password...", key="ext_pass")

        if st.button("Ekstrak & Dekripsi PDF", type="primary", use_container_width=True):
            if stego_image and ext_password:
                with st.spinner("Memvalidasi header & mendekripsi..."):
                    try:
                        st.session_state.pdf_result = extract_pdf(
                            stego_image.getvalue(),
                            ext_password
                        )
                        st.success("Autentikasi berhasil! Dokumen PDF siap diunduh.")
                    except Exception:
                        st.session_state.pdf_result = None
                        st.error("Ekstraksi gagal. Password salah, format tidak didukung, atau gambar telah dimodifikasi.")
            else:
                st.warning("Unggah gambar PNG stego dan masukkan password.")

        if st.session_state.pdf_result:
            st.download_button(
                label="Unduh Dokumen PDF Asli",
                data=st.session_state.pdf_result,
                file_name="recovered_document.pdf",
                mime="application/pdf",
                use_container_width=True
            )

# ==========================================================
# PANEL BAWAH: LIVE PREVIEW, 3 METRIK & PROGRESS BAR
# ==========================================================
if is_embed and cover_image:
    with st.container(border=True):
        st.markdown('<div class="cv-preview-card"></div>', unsafe_allow_html=True)
        st.markdown("<h4>Preview Gambar Sampul &amp; Analisis Kapasitas</h4>", unsafe_allow_html=True)

        prev_col, met_col = st.columns([1, 2], gap="large")
        try:
            img_preview = Image.open(BytesIO(cover_image.getvalue()))
            w, h = img_preview.size
            max_bytes = max(((w * h * 3) // 8) - 58, 1)  # dikurangi 42B header + 16B tag
            max_kb = max_bytes / 1024

            pdf_bytes_len = len(pdf_file.getvalue()) if pdf_file else 0
            pdf_kb = pdf_bytes_len / 1024
            usage_pct = (pdf_bytes_len / max_bytes) * 100

            with prev_col:
                st.image(img_preview, caption=f"{cover_image.name} ({w} × {h} px)", use_container_width=True)

            with met_col:
                m1, m2, m3 = st.columns(3)
                m1.metric("Kapasitas Gambar", f"{max_kb:.1f} KB")
                m2.metric("Ukuran PDF", f"{pdf_kb:.1f} KB" if pdf_file else "Belum ada")
                m3.metric("Kapasitas Terpakai", f"{usage_pct:.1f}%")

                st.write("")
                st.progress(min(usage_pct / 100.0, 1.0))

                if not pdf_file:
                    st.caption("Unggah dokumen PDF untuk melihat persentase kapasitas yang terpakai.")
                elif usage_pct > 100:
                    st.error("Ukuran PDF melebihi kapasitas gambar! Gunakan gambar dengan resolusi lebih besar atau PDF lebih kecil.")
                elif usage_pct > 80:
                    st.warning("Kapasitas hampir penuh (>80%). Disarankan menggunakan Mode 3 (Adaptif Tepi).")
                else:
                    st.success("Kapasitas gambar aman dan mencukupi untuk penyisipan.")
        except Exception:
            st.warning("Tidak dapat memuat preview gambar.")

elif not is_embed and stego_image:
    with st.container(border=True):
        st.markdown('<div class="cv-preview-card"></div>', unsafe_allow_html=True)
        st.markdown("<h4>Preview Gambar Stego</h4>", unsafe_allow_html=True)

        prev_col, info_col = st.columns([1, 2], gap="large")
        try:
            img_stego = Image.open(BytesIO(stego_image.getvalue()))
            w, h = img_stego.size
            file_kb = len(stego_image.getvalue()) / 1024

            with prev_col:
                st.image(img_stego, caption=f"{stego_image.name} ({w} × {h} px)", use_container_width=True)

            with info_col:
                m1, m2 = st.columns(2)
                m1.metric("Resolusi Gambar", f"{w} × {h} px")
                m2.metric("Ukuran Berkas PNG", f"{file_kb:.1f} KB")
                st.caption("Mode penempatan bit akan dibaca secara otomatis dari header 42 byte saat ekstraksi dijalankan.")
        except Exception:
            st.warning("Tidak dapat memuat preview gambar stego.")
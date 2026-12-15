import io
import streamlit as st
from PIL import Image, ImageDraw
from vigenere import vigenere_encrypt, vigenere_decrypt, normalize_text
from lsb import embed_lsb, extract_lsb
from metrics import calculate_metrics

st.set_page_config(
    page_title="Secret Message Bouquet | Hybrid Crypto-Stego",
    page_icon="💐",
    layout="centered"
)

# ================= CUSTOM PROFESSIONAL CSS =================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');

/* Background & Typography */
html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', sans-serif;
}

.stApp {
    background: linear-gradient(135deg, #fdf8f5 0%, #f6ebe6 50%, #efe2dc 100%);
    color: #3d2c2e;
}

/* Main Container Card */
.block-container {
    background: rgba(255, 255, 255, 0.88);
    backdrop-filter: blur(12px);
    border-radius: 24px;
    padding: 2.5rem 2.5rem 3rem 2.5rem !important;
    margin-top: 2rem;
    margin-bottom: 2rem;
    box-shadow: 0 20px 45px rgba(92, 61, 66, 0.08);
    border: 1px solid rgba(255, 255, 255, 0.9);
}

/* Header Hero Banner */
.hero-box {
    background: linear-gradient(135deg, #6d4c41 0%, #8d6e63 55%, #a1887f 100%);
    padding: 28px 24px;
    border-radius: 18px;
    color: #ffffff;
    text-align: center;
    margin-bottom: 24px;
    box-shadow: 0 10px 25px rgba(109, 76, 65, 0.22);
}
.hero-badge {
    display: inline-block;
    background: rgba(255, 255, 255, 0.18);
    padding: 4px 14px;
    border-radius: 50px;
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: 0.8px;
    text-transform: uppercase;
    margin-bottom: 8px;
}
.hero-title {
    font-family: 'Playfair Display', serif;
    font-size: 2.1rem;
    font-weight: 700;
    margin: 0;
    letter-spacing: 0.3px;
}
.hero-sub {
    font-size: 0.92rem;
    opacity: 0.92;
    margin-top: 6px;
    margin-bottom: 0;
}

/* Custom Tabs */
.stTabs [data-baseweb="tab-list"] {
    gap: 10px;
    background-color: #f3eae6;
    padding: 6px;
    border-radius: 14px;
}
.stTabs [data-baseweb="tab"] {
    height: 44px;
    border-radius: 10px;
    font-weight: 600;
    color: #6d4c41;
    padding: 0 18px;
    transition: all 0.2s ease;
}
.stTabs [aria-selected="true"] {
    background-color: #ffffff !important;
    color: #5d4037 !important;
    box-shadow: 0 4px 12px rgba(93, 64, 55, 0.1);
}

/* Inputs & Textareas */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea {
    border-radius: 12px !important;
    border: 1.5px solid #e0d2cc !important;
    background-color: #fffdfc !important;
    padding: 10px 14px !important;
    transition: border-color 0.2s, box-shadow 0.2s;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: #8d6e63 !important;
    box-shadow: 0 0 0 3px rgba(141, 110, 99, 0.15) !important;
}

/* File Uploader */
[data-testid="stFileUploader"] {
    background-color: #faf5f2;
    border: 1.5px dashed #c7b2a9;
    border-radius: 14px;
    padding: 12px;
}

/* Primary Buttons */
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #795548 0%, #5d4037 100%) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 0.65rem 1.2rem !important;
    font-weight: 600 !important;
    font-size: 1rem !important;
    letter-spacing: 0.3px;
    box-shadow: 0 8px 20px rgba(93, 64, 55, 0.25) !important;
    transition: transform 0.15s ease, box-shadow 0.15s ease !important;
}
.stButton > button[kind="primary"]:hover {
    transform: translateY(-2px);
    box-shadow: 0 12px 24px rgba(93, 64, 55, 0.32) !important;
}

/* Download Button */
.stDownloadButton > button {
    background: linear-gradient(135deg, #2e7d32 0%, #1b5e20 100%) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    font-weight: 600 !important;
    padding: 0.6rem 1.2rem !important;
    box-shadow: 0 6px 18px rgba(46, 125, 50, 0.25) !important;
}

/* Metric Cards */
[data-testid="stMetric"] {
    background: #faf5f2;
    border: 1px solid #eadcd6;
    padding: 16px 20px;
    border-radius: 14px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.02);
}

/* Secret Message Result Card */
.secret-card {
    background: linear-gradient(135deg, #fff9f5 0%, #f8ece6 100%);
    border-left: 5px solid #795548;
    border-radius: 14px;
    padding: 20px 24px;
    margin-top: 14px;
    margin-bottom: 12px;
    box-shadow: 0 8px 20px rgba(121, 85, 72, 0.08);
}
.secret-label {
    font-size: 0.78rem;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: #8d6e63;
    font-weight: 700;
    margin-bottom: 6px;
}
.secret-text {
    font-size: 1.25rem;
    font-weight: 700;
    color: #3e2723;
    word-break: break-word;
    letter-spacing: 0.5px;
}
</style>
""", unsafe_allow_html=True)

def generate_sample_bouquet_card() -> Image.Image:
    """Membuat sampel kartu ucapan buket digital gradasi estetis (PNG 24-bit)."""
    width, height = 600, 800
    img = Image.new("RGB", (width, height))
    draw = ImageDraw.Draw(img)
    for y in range(height):
        r = int(245 - (y / height) * 35)
        g = int(225 - (y / height) * 45)
        b = int(230 - (y / height) * 30)
        draw.line([(0, y), (width, y)], fill=(r, g, b))
    draw.rectangle([30, 30, width - 30, height - 30], outline=(180, 120, 140), width=4)
    draw.ellipse([200, 220, 400, 420], fill=(235, 160, 180), outline=(190, 100, 130), width=3)
    draw.polygon([(230, 390), (370, 390), (300, 580)], fill=(215, 185, 150))
    return img

# ================= HERO HEADER =================
st.markdown("""
<div class="hero-box">
    <div class="hero-badge">Defense-in-Depth Security</div>
    <h1 class="hero-title">💐 Secret Message Bouquet</h1>
    <p class="hero-sub">Hybrid Vigenère Cipher &amp; LSB Steganography Interactive E-Card</p>
</div>
""", unsafe_allow_html=True)

tab_pengirim, tab_penerima = st.tabs([
    " Pengirim (Enkripsi & Sisip)", 
    " Penerima (Ekstrak & Dekripsi)"
])

# ================= TAB PENGIRIM =================
with tab_pengirim:
    st.markdown("####  Buat Kartu Ucapan Rahasia")
    
    use_sample = st.checkbox("Gunakan Kartu Buket Digital Bawaan (PNG 24-bit)", value=True)
    uploaded_cover = None
    if not use_sample:
        uploaded_cover = st.file_uploader("Unggah Cover Image Kartu Ucapan (Wajib .PNG)", type=["png"])

    plaintext_input = st.text_area(
        "Pesan Rahasia (Plaintext)", 
        placeholder="Contoh: SEKRET atau ucapan spesial untuk penerima...",
        help="Karakter selain huruf A-Z dan spasi otomatis dinormalisasi sesuai spesifikasi sistem."
    )
    key_encrypt = st.text_input("Kunci Rahasia Vigenère (Huruf A-Z)", type="password", placeholder="Contoh: BUNGA")

    if st.button("🔒 Enkripsi & Sembunyikan Pesan", type="primary", use_container_width=True):
        try:
            if use_sample:
                cover_img = generate_sample_bouquet_card()
            else:
                if uploaded_cover is None:
                    st.error("Silakan unggah file gambar cover berformat .PNG terlebih dahulu!")
                    st.stop()
                cover_img = Image.open(uploaded_cover)

            normalized_p = normalize_text(plaintext_input)
            ciphertext = vigenere_encrypt(plaintext_input, key_encrypt)
            stego_img = embed_lsb(cover_img, ciphertext)
            mse_val, psnr_val = calculate_metrics(cover_img, stego_img)

            st.success("✅ Pesan berhasil diamankan dengan Vigenère Cipher dan disisipkan ke piksel LSB!")

            col_info1, col_info2 = st.columns(2)
            with col_info1:
                st.metric("Mean Squared Error (MSE)", f"{mse_val:.6f}")
            with col_info2:
                st.metric("PSNR (Standar ≥ 40 dB)", f"{psnr_val:.2f} dB")

            with st.expander("🔍 Lihat Detail Proses Kriptografi & Steganografi"):
                st.write(f"**Plaintext Ternormalisasi:** `{normalized_p}`")
                st.write(f"**Ciphertext (Vigenère):** `{ciphertext}`")

            col_img1, col_img2 = st.columns(2)
            with col_img1:
                st.image(cover_img, caption="Cover Image Asli", use_container_width=True)
            with col_img2:
                st.image(stego_img, caption="Stego-Image (Pesan Tersisip)", use_container_width=True)

            buf = io.BytesIO()
            stego_img.save(buf, format="PNG")
            byte_im = buf.getvalue()

            st.download_button(
                label="⬇️ Unduh Stego-Image (.PNG Lossless)",
                data=byte_im,
                file_name="secret_bouquet_card.png",
                mime="image/png",
                use_container_width=True
            )
            st.info("💡 **Catatan Distribusi:** Kirim file ini sebagai **Dokumen/File** (bukan foto biasa) lewat WhatsApp/Email agar kompresi tidak merusak bit LSB.")

        except Exception as e:
            st.error(f"Terjadi kesalahan: {e}")

# ================= TAB PENERIMA =================
with tab_penerima:
    st.markdown("#### 🔓 Buka Pesan dari Kartu Ucapan")
    
    uploaded_stego = st.file_uploader("Unggah File Stego-Image Kartu Ucapan (.PNG)", type=["png"], key="stego_up")
    key_decrypt = st.text_input("Masukkan Kunci Rahasia", type="password", placeholder="Contoh: BUNGA", key="key_dec")

    if st.button("🔓 Ekstrak & Dekripsi Pesan", type="primary", use_container_width=True):
        try:
            if uploaded_stego is None:
                st.error("Silakan unggah file stego-image (.PNG) terlebih dahulu!")
                st.stop()
            if not normalize_text(key_decrypt):
                st.error("Kunci rahasia tidak boleh kosong!")
                st.stop()

            stego_in = Image.open(uploaded_stego)
            extracted_cipher = extract_lsb(stego_in)
            decrypted_plain = vigenere_decrypt(extracted_cipher, key_decrypt)

            st.success("✅ Pesan rahasia berhasil diekstrak dari piksel dan didekripsi!")
            
            st.markdown(f"""
            <div class="secret-card">
                <div class="secret-label">💌 Isi Pesan Rahasia (Plaintext)</div>
                <div class="secret-text">{decrypted_plain}</div>
            </div>
            """, unsafe_allow_html=True)
            
            st.caption(f"Ciphertext terenkripsi yang terekstrak dari piksel gambar: `{extracted_cipher}`")

        except Exception as e:
            st.error(f"Gagal membuka pesan: {e}")
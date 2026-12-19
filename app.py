import streamlit as st
from PIL import Image, ImageDraw
import io
import qrcode
import hashlib
import base64
from datetime import datetime, date
from urllib.parse import quote

# Import modul sesuai nama fungsi ASLI kamu
from vigenere import vigenere_encrypt, vigenere_decrypt
from lsb import embed_lsb, extract_lsb
from metrics import calculate_metrics

# 1. Konfigurasi Halaman
st.set_page_config(
    page_title="Secret Message Bouquet",
    page_icon="✿",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# 2. Custom CSS Editorial Florist (Lavender & Clean White) + Responsif Laptop & HP
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,500;0,600;0,700;1,500&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

    /* Background & Typography */
    .stApp {
        background-color: #FAF8FC;
        color: #2E2538;
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    .block-container {
        max-width: 1060px;
        padding-top: 1.5rem;
        padding-bottom: 3rem;
        padding-left: 1.25rem;
        padding-right: 1.25rem;
    }

    /* Hide Streamlit default anchor icons & chrome feel */
    h1 a, h2 a, h3 a, h4 a { display: none !important; }
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }

    /* Hero Banner ala Florist Boutique */
    .florist-hero {
        background: linear-gradient(120deg, #F1EAF8 0%, #FFFFFF 55%, #EBE2F6 100%);
        border: 1px solid #E3D7F0;
        border-radius: 20px;
        padding: 2.2rem 2rem;
        text-align: center;
        margin-bottom: 1.5rem;
    }
    .florist-eyebrow {
        font-family: 'Plus Jakarta Sans', sans-serif;
        font-size: 0.72rem;
        letter-spacing: 2.4px;
        text-transform: uppercase;
        color: #7D649E;
        font-weight: 600;
        margin-bottom: 0.5rem;
    }
    .florist-title {
        font-family: 'Playfair Display', serif;
        font-size: 2.4rem;
        font-weight: 600;
        color: #3A2952;
        margin: 0;
        line-height: 1.15;
    }
    .florist-tagline {
        font-family: 'Playfair Display', serif;
        font-style: italic;
        font-size: 1.05rem;
        color: #6B5785;
        margin-top: 0.5rem;
    }

    /* Strip Fitur Minimalis ala Menu Ikon Toko Bunga */
    .feature-strip {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 12px;
        margin-bottom: 1.6rem;
    }
    .feature-item {
        background: #FFFFFF;
        border: 1px solid #EAE1F2;
        border-radius: 14px;
        padding: 0.85rem 0.6rem;
        text-align: center;
    }
    .feature-item-title {
        font-size: 0.78rem;
        font-weight: 700;
        color: #4B3863;
        letter-spacing: 0.3px;
        text-transform: uppercase;
    }
    .feature-item-sub {
        font-size: 0.72rem;
        color: #87769C;
        margin-top: 2px;
    }

    /* Clean Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        justify-content: center;
        border-bottom: 1px solid #E5DBEE;
        padding-bottom: 6px;
        margin-bottom: 1.4rem;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: transparent;
        border-radius: 10px;
        padding: 8px 20px;
        font-size: 0.9rem;
        font-weight: 600;
        color: #6B5785;
        border: none;
    }
    .stTabs [aria-selected="true"] {
        background-color: #5E437E !important;
        color: #FFFFFF !important;
    }
    .stTabs [data-baseweb="tab-highlight"] {
        display: none;
    }

    /* Section Headings */
    .sec-label {
        font-family: 'Playfair Display', serif;
        font-size: 1.3rem;
        font-weight: 600;
        color: #3A2952;
        margin-bottom: 0.8rem;
    }

    /* Card Surface */
    .clean-card {
        background-color: #FFFFFF;
        border: 1px solid #EAE1F2;
        border-radius: 16px;
        padding: 1.35rem 1.5rem;
        margin-bottom: 1rem;
    }
    .clean-card p {
        font-size: 0.88rem;
        line-height: 1.55;
        color: #4A3D59;
        margin-bottom: 0.85rem;
    }
    .clean-card p:last-child {
        margin-bottom: 0;
    }
    .divider {
        border: 0;
        border-top: 1px solid #F0E8F6;
        margin: 0.85rem 0;
    }

    /* Hint / Pertanyaan Kunci */
    .hint-note {
        background-color: #F4EEFA;
        border-left: 3px solid #6E5094;
        border-radius: 8px;
        padding: 0.9rem 1.1rem;
        margin-bottom: 1rem;
        font-size: 0.92rem;
        color: #3A2952;
    }

    /* Buttons */
    .stButton > button, .stDownloadButton > button {
        width: 100%;
        border-radius: 10px;
        font-weight: 600;
        font-size: 0.9rem;
        padding: 0.68rem 1rem;
        background-color: #5E437E;
        color: #FFFFFF;
        border: 1px solid #5E437E;
        transition: background-color 0.2s ease;
    }
    .stButton > button:hover, .stDownloadButton > button:hover {
        background-color: #4A3366;
        border-color: #4A3366;
        color: #FFFFFF;
    }

    /* Metric Box */
    [data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #EAE1F2;
        border-radius: 12px;
        padding: 12px 16px;
    }

    /* Pop-Up Message Box */
    .popup-letter {
        background: #FAF8FC;
        border: 1px solid #DFD2EC;
        border-radius: 14px;
        padding: 1.8rem 1.4rem;
        text-align: center;
        margin: 0.6rem 0 1.2rem 0;
    }
    .popup-letter-label {
        font-size: 0.72rem;
        letter-spacing: 2px;
        text-transform: uppercase;
        color: #7D649E;
        font-weight: 600;
        margin-bottom: 0.7rem;
    }
    .popup-letter-text {
        font-family: 'Playfair Display', serif;
        font-size: 1.45rem;
        font-weight: 600;
        color: #3A2952;
        word-wrap: break-word;
        line-height: 1.4;
    }

    /* Responsive Mobile (HP) */
    @media (max-width: 768px) {
        .block-container {
            padding-top: 1rem;
            padding-left: 0.85rem;
            padding-right: 0.85rem;
        }
        .florist-hero {
            padding: 1.5rem 1.1rem;
            border-radius: 16px;
        }
        .florist-title {
            font-size: 1.75rem;
        }
        .florist-tagline {
            font-size: 0.92rem;
        }
        .feature-strip {
            grid-template-columns: repeat(2, 1fr);
            gap: 8px;
        }
        .stTabs [data-baseweb="tab"] {
            padding: 8px 12px;
            font-size: 0.82rem;
        }
    }
</style>
""", unsafe_allow_html=True)

# 3. Fungsi Helper Kriptografi Lanjutan (SHA-256 + Hybrid XOR + Time-Lock)
def derive_key_letters(raw_key: str) -> str:
    digest = hashlib.sha256(raw_key.strip().lower().encode("utf-8")).digest()
    return "".join(chr(65 + (b % 26)) for b in digest[:16])

def xor_transform(text: str, raw_key: str) -> str:
    key_bytes = hashlib.sha256(raw_key.strip().lower().encode("utf-8")).digest()
    text_bytes = text.encode("utf-8")
    xored = bytes([b ^ key_bytes[i % len(key_bytes)] for i, b in enumerate(text_bytes)])
    return base64.urlsafe_b64encode(xored).decode("ascii")

def xor_reverse(b64_text: str, raw_key: str) -> str:
    key_bytes = hashlib.sha256(raw_key.strip().lower().encode("utf-8")).digest()
    xored = base64.urlsafe_b64decode(b64_text.encode("ascii"))
    orig_bytes = bytes([b ^ key_bytes[i % len(key_bytes)] for i, b in enumerate(xored)])
    return orig_bytes.decode("utf-8")

def compute_integrity_hash(data: str) -> str:
    return hashlib.sha256(data.encode("utf-8")).hexdigest()[:10]

def pack_payload(plaintext: str, raw_key: str, hint: str, unlock_date_str: str) -> tuple[str, str]:
    vig_key = derive_key_letters(raw_key)
    vig_cipher = vigenere_encrypt(plaintext, vig_key)
    hybrid_cipher = xor_transform(vig_cipher, raw_key)
    sig = compute_integrity_hash(f"{hybrid_cipher}|{hint}|{unlock_date_str}")
    hint_b64 = base64.urlsafe_b64encode(hint.encode("utf-8")).decode("ascii") if hint else "NONE"
    packed = f"{hybrid_cipher}~{hint_b64}~{unlock_date_str}~{sig}"
    return packed, vig_cipher

def unpack_and_verify(packed: str) -> dict:
    parts = packed.split("~")
    if len(parts) != 4:
        raise ValueError("Format payload tidak valid atau gambar bukan hasil Secret Message Bouquet.")
    hybrid_cipher, hint_b64, unlock_date_str, sig = parts
    hint = "" if hint_b64 == "NONE" else base64.urlsafe_b64decode(hint_b64.encode("ascii")).decode("utf-8")
    expected_sig = compute_integrity_hash(f"{hybrid_cipher}|{hint}|{unlock_date_str}")
    return {
        "hybrid_cipher": hybrid_cipher,
        "hint": hint,
        "unlock_date": unlock_date_str,
        "sig": sig,
        "is_valid": (sig == expected_sig)
    }

def decrypt_payload(hybrid_cipher: str, raw_key: str) -> tuple[str, str]:
    vig_cipher = xor_reverse(hybrid_cipher, raw_key)
    vig_key = derive_key_letters(raw_key)
    plaintext = vigenere_decrypt(vig_cipher, vig_key)
    return plaintext, vig_cipher

def attach_qr_for_print(base_img: Image.Image, scan_url: str) -> Image.Image:
    card = base_img.copy().convert("RGB")
    qr = qrcode.QRCode(box_size=4, border=2)
    qr.add_data(scan_url)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="#3A2952", back_color="#FFFFFF").convert("RGB")

    qr_size = max(115, int(card.width * 0.19))
    qr_img = qr_img.resize((qr_size, qr_size), Image.Resampling.NEAREST)

    margin = 20
    pad = 8
    pos_x = card.width - qr_size - margin
    pos_y = card.height - qr_size - margin

    draw = ImageDraw.Draw(card)
    draw.rounded_rectangle(
        [pos_x - pad, pos_y - pad, pos_x + qr_size + pad, pos_y + qr_size + pad],
        radius=12,
        fill="#FFFFFF",
        outline="#DFD2EC",
        width=2
    )
    card.paste(qr_img, (pos_x, pos_y))
    return card

# 4. Pop-Up Modal untuk Menampilkan Pesan
@st.dialog("Pesan Rahasia Terbuka", width="small")
def show_secret_popup(plaintext: str, vig_cipher: str, integrity_hash: str):
    st.balloons()
    st.markdown(f"""
    <div class="popup-letter">
        <div class="popup-letter-label">Integritas Terverifikasi · SHA-256</div>
        <div class="popup-letter-text">{plaintext}</div>
    </div>
    """, unsafe_allow_html=True)
    with st.expander("Detail Kriptografi"):
        st.caption(f"**Hash Integritas (SHA-256):** `{integrity_hash}`")
        st.caption("**Ciphertext Vigenère:**")
        st.code(vig_cipher, language="text")
    if st.button("Tutup Kartu"):
        st.rerun()

# 5. Header Boutique Florist
st.markdown("""
<div class="florist-hero">
    <div class="florist-eyebrow">Digital &amp; Printable Keepsake</div>
    <h1 class="florist-title">Secret Message Bouquet</h1>
    <div class="florist-tagline">Bunga yang menyimpan kata, hanya terbuka untuk yang tahu kuncinya.</div>
</div>

<div class="feature-strip">
    <div class="feature-item">
        <div class="feature-item-title">Enkripsi Hibrida</div>
        <div class="feature-item-sub">Vigenère &amp; XOR</div>
    </div>
    <div class="feature-item">
        <div class="feature-item-title">Steganografi LSB</div>
        <div class="feature-item-sub">Citra PNG 24-bit</div>
    </div>
    <div class="feature-item">
        <div class="feature-item-title">QR Siap Cetak</div>
        <div class="feature-item-sub">Scan lewat kamera HP</div>
    </div>
    <div class="feature-item">
        <div class="feature-item-title">Keaslian Data</div>
        <div class="feature-item-sub">SHA-256 &amp; Time-Lock</div>
    </div>
</div>
""", unsafe_allow_html=True)

# Deteksi apakah penerima datang dari hasil Scan QR Code (?p=...)
query_payload = st.query_params.get("p", "")

# 6. Tabs Utama
tab_sender, tab_receiver = st.tabs(["Buat Kartu (Pengirim)", "Buka Kartu (Penerima)"])

# ==============================================================================
# TAB 1: PENGIRIM
# ==============================================================================
with tab_sender:
    col_form, col_preview = st.columns([1.05, 1], gap="large")

    with col_form:
        st.markdown('<div class="sec-label">1. Rancang Kartu &amp; Pesan</div>', unsafe_allow_html=True)
        uploaded_cover = st.file_uploader(
            "Unggah Desain Kartu Ucapan (PNG / JPG)",
            type=["png", "jpg", "jpeg"],
            key="cover_uploader"
        )
        plaintext_input = st.text_area(
            "Pesan Rahasia",
            placeholder="Contoh: HAIIISELAMATANNIV",
            height=85
        )
        hint_input = st.text_input(
            "Pertanyaan Kunci untuk Penerima (Opsional)",
            placeholder="Contoh: Tanggal pertama kali kita bertemu?"
        )
        key_input = st.text_input(
            "Jawaban / Kunci Rahasia",
            type="password",
            placeholder="Masukkan kata kunci"
        )

        use_timelock = st.checkbox("Aktifkan Time-Lock (buka pada tanggal tertentu)")
        unlock_date_str = "OPEN"
        if use_timelock:
            picked_date = st.date_input("Tanggal Boleh Dibuka", value=date.today())
            unlock_date_str = picked_date.strftime("%Y-%m-%d")

        app_url_base = st.text_input(
            "Tautan Aplikasi (Untuk QR Cetak)",
            value="https://app-message-bouquet-dxbyrj4vx6gzivf7e8ko89.streamlit.app",
            help="Ganti dengan link Streamlit Cloud kamu yang aktif agar QR bisa langsung di-scan dari HP."
        )
        btn_embed = st.button("Enkripsi & Buat Kartu")

    with col_preview:
        st.markdown('<div class="sec-label">2. Pratinjau &amp; Unduhan</div>', unsafe_allow_html=True)
        if btn_embed:
            if not uploaded_cover or not plaintext_input or not key_input:
                st.warning("Lengkapi gambar kartu, pesan rahasia, dan kunci terlebih dahulu.")
            else:
                try:
                    cover_img = Image.open(uploaded_cover).convert("RGB")
                    packed_payload, vig_cipher = pack_payload(
                        plaintext_input, key_input, hint_input, unlock_date_str
                    )

                    # Sisipkan ke gambar menggunakan fungsi ASLI embed_lsb
                    stego_img = embed_lsb(cover_img, packed_payload)

                    # Evaluasi MSE & PSNR menggunakan fungsi ASLI calculate_metrics
                    mse_val, psnr_val = calculate_metrics(cover_img, stego_img)

                    # Buat versi cetak ber-QR Code
                    scan_link = f"{app_url_base.rstrip('/')}/?p={quote(packed_payload)}"
                    printable_img = attach_qr_for_print(cover_img, scan_link)

                    m1, m2 = st.columns(2)
                    m1.metric("Nilai MSE", f"{mse_val:.6f}")
                    m2.metric("Nilai PSNR", f"{psnr_val:.2f} dB")

                    sub_dig, sub_prt = st.tabs(["Digital (LSB PNG)", "Cetak (QR Code)"])

                    with sub_dig:
                        st.image(stego_img, caption="Kirim sebagai Dokumen agar bit LSB tetap utuh", use_container_width=True)
                        buf_stego = io.BytesIO()
                        stego_img.save(buf_stego, format="PNG")
                        st.download_button(
                            "Unduh Kartu Digital (PNG)",
                            data=buf_stego.getvalue(),
                            file_name="stego_bouquet_digital.png",
                            mime="image/png"
                        )

                    with sub_prt:
                        st.image(printable_img, caption="Siap dicetak dan ditempel pada buket", use_container_width=True)
                        buf_print = io.BytesIO()
                        printable_img.save(buf_print, format="PNG")
                        st.download_button(
                            "Unduh Kartu Cetak (QR)",
                            data=buf_print.getvalue(),
                            file_name="bouquet_print_qr.png",
                            mime="image/png"
                        )

                    with st.expander("Detail Enkripsi & Integritas"):
                        st.caption("**Ciphertext Vigenère (Kunci SHA-256):**")
                        st.code(vig_cipher, language="text")
                        st.caption(f"**Time-Lock:** `{unlock_date_str}`")
                        st.caption(f"**Hash SHA-256:** `{packed_payload.split('~')[-1]}`")

                except Exception as e:
                    st.error(f"Terjadi kesalahan: {e}")
        else:
            st.markdown("""
            <div class="clean-card">
                <p>Unggah desain kartu ucapan di panel kiri, tulis pesan rahasia dan kunci, lalu tekan <b>Enkripsi &amp; Buat Kartu</b>.</p>
                <hr class="divider">
                <p><b>Dua versi akan otomatis dibuat:</b><br>
                Kartu <b>Digital (PNG)</b> yang menyembunyikan pesan di piksel LSB, serta kartu <b>Cetak (QR Code)</b> yang siap ditempel pada buket bunga.</p>
            </div>
            """, unsafe_allow_html=True)

# ==============================================================================
# TAB 2: PENERIMA (SUPPORT FILE LSB & SCAN QR)
# ==============================================================================
with tab_receiver:
    col_rec_left, col_rec_right = st.columns([1.05, 1], gap="large")

    with col_rec_left:
        if query_payload:
            st.markdown('<div class="sec-label">Kartu dari Scan QR</div>', unsafe_allow_html=True)
            try:
                info = unpack_and_verify(query_payload)
                if not info["is_valid"]:
                    st.error("Peringatan: Data QR terindikasi telah diubah atau tidak asli.")
                else:
                    if info["hint"]:
                        st.markdown(f'<div class="hint-note"><b>Pertanyaan Kunci:</b><br>{info["hint"]}</div>', unsafe_allow_html=True)

                    locked = False
                    if info["unlock_date"] != "OPEN":
                        target = datetime.strptime(info["unlock_date"], "%Y-%m-%d").date()
                        if date.today() < target:
                            locked = True
                            sisa = (target - date.today()).days
                            st.warning(f"Time-Lock aktif. Pesan baru dapat dibuka pada {info['unlock_date']} ({sisa} hari lagi).")

                    if not locked:
                        qr_key = st.text_input("Jawaban / Kunci Rahasia", type="password", key="qr_key")
                        if st.button("Buka Pesan Rahasia", key="btn_open_qr"):
                            if not qr_key:
                                st.warning("Masukkan kunci rahasia terlebih dahulu.")
                            else:
                                try:
                                    plaintext, vig_cipher = decrypt_payload(info["hybrid_cipher"], qr_key)
                                    show_secret_popup(plaintext, vig_cipher, info["sig"])
                                except Exception:
                                    st.error("Kunci salah atau pesan gagal didekripsi.")
            except Exception as e:
                st.error(f"Gagal membaca QR: {e}")

        else:
            st.markdown('<div class="sec-label">1. Buka dari File Digital (PNG)</div>', unsafe_allow_html=True)
            uploaded_stego = st.file_uploader(
                "Unggah Kartu Stego-Image PNG",
                type=["png"],
                key="stego_uploader"
            )
            lsb_info = None
            if uploaded_stego:
                try:
                    stego_in = Image.open(uploaded_stego).convert("RGB")
                    raw_packed = extract_lsb(stego_in)
                    lsb_info = unpack_and_verify(raw_packed)

                    if not lsb_info["is_valid"]:
                        st.error("Peringatan: Gambar atau pesan terindikasi telah dimodifikasi.")
                    else:
                        st.success("Gambar asli. Integritas SHA-256 valid.")
                        if lsb_info["hint"]:
                            st.markdown(f'<div class="hint-note"><b>Pertanyaan Kunci:</b><br>{lsb_info["hint"]}</div>', unsafe_allow_html=True)
                except Exception as e:
                    st.error(f"Gagal mengekstrak pesan LSB: {e}")

            locked_lsb = False
            if lsb_info and lsb_info["is_valid"] and lsb_info["unlock_date"] != "OPEN":
                target = datetime.strptime(lsb_info["unlock_date"], "%Y-%m-%d").date()
                if date.today() < target:
                    locked_lsb = True
                    sisa = (target - date.today()).days
                    st.warning(f"Time-Lock aktif. Pesan baru dapat dibuka pada {lsb_info['unlock_date']} ({sisa} hari lagi).")

            if not locked_lsb:
                lsb_key = st.text_input("Jawaban / Kunci Rahasia", type="password", key="lsb_key")
                if st.button("Ekstrak & Buka Pesan"):
                    if not uploaded_stego or not lsb_key or not lsb_info:
                        st.warning("Unggah file PNG yang valid dan masukkan kunci rahasia.")
                    elif not lsb_info["is_valid"]:
                        st.error("Pesan tidak dapat dibuka karena gagal uji integritas SHA-256.")
                    else:
                        try:
                            plaintext, vig_cipher = decrypt_payload(lsb_info["hybrid_cipher"], lsb_key)
                            show_secret_popup(plaintext, vig_cipher, lsb_info["sig"])
                        except Exception:
                            st.error("Kunci salah atau pesan gagal didekripsi.")

    with col_rec_right:
        st.markdown('<div class="sec-label">2. Panduan Membuka Kartu</div>', unsafe_allow_html=True)
        st.markdown("""
        <div class="clean-card">
            <p><b>Kartu Cetak (Buket Fisik)</b><br>
            Arahkan kamera HP ke QR Code di pojok kanan bawah kartu. Halaman ini akan langsung terbuka dan menampilkan pertanyaan kunci.</p>
            <hr class="divider">
            <p><b>Kartu Digital (PNG)</b><br>
            Unggah file <code>.png</code> di panel kiri, lalu masukkan kunci rahasia. Pesan akan muncul dalam tampilan pop-up.</p>
            <hr class="divider">
            <p><b>Verifikasi Keaslian</b><br>
            Setiap kartu dilindungi hash SHA-256 sehingga sistem akan memberi peringatan jika pesan pernah diubah.</p>
        </div>
        """, unsafe_allow_html=True)

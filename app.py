import streamlit as st
from PIL import Image, ImageDraw
import io
import qrcode
import hashlib
import base64
from datetime import datetime, date
from urllib.parse import quote

# Import modul kamu yang sudah ada
from vigenere import encrypt_vigenere, decrypt_vigenere
from lsb import embed_message, extract_message
from metrics import calculate_mse, calculate_psnr

# 1. Konfigurasi Halaman
st.set_page_config(
    page_title="Secret Message Bouquet",
    page_icon="💐",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# 2. Custom CSS Proporsional & Estetis (Pastel Warm Cream & Dusty Rose)
st.markdown("""
<style>
    .stApp {
        background-color: #FAF6F3;
        color: #3E2723;
    }
    .block-container {
        max-width: 1120px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }
    .hero-card {
        background: linear-gradient(135deg, #FFFFFF 0%, #FDF2F0 100%);
        border: 1px solid #EBDAD3;
        border-radius: 18px;
        padding: 2rem 2.2rem;
        text-align: center;
        margin-bottom: 1.6rem;
        box-shadow: 0 4px 16px rgba(109, 76, 65, 0.05);
    }
    .hero-title {
        font-size: 2.15rem;
        font-weight: 800;
        color: #4A3228;
        margin: 0;
        letter-spacing: -0.5px;
    }
    .hero-sub {
        font-size: 0.98rem;
        color: #8D6E63;
        margin-top: 0.5rem;
    }
    .badge-row {
        display: flex;
        flex-wrap: wrap;
        justify-content: center;
        gap: 8px;
        margin-top: 1rem;
    }
    .badge {
        background-color: #F3E9E4;
        color: #5D4037;
        border: 1px solid #E2D1C9;
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
    }
    .panel-card {
        background-color: #FFFFFF;
        border: 1px solid #EBDAD3;
        border-radius: 16px;
        padding: 1.35rem 1.45rem;
        box-shadow: 0 3px 12px rgba(109, 76, 65, 0.04);
        margin-bottom: 1rem;
    }
    .hint-box {
        background-color: #FDF2F0;
        border-left: 4px solid #C8A297;
        border-radius: 8px;
        padding: 0.9rem 1.1rem;
        margin-bottom: 1rem;
        font-size: 0.95rem;
        color: #4A3228;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
        justify-content: center;
        margin-bottom: 1.2rem;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #F3E9E4;
        border-radius: 12px;
        padding: 10px 22px;
        font-weight: 600;
        color: #5D4037;
        border: 1px solid #E5D5CE;
    }
    .stTabs [aria-selected="true"] {
        background-color: #8D6E63 !important;
        color: #FFFFFF !important;
        border-color: #8D6E63 !important;
    }
    .stButton > button, .stDownloadButton > button {
        width: 100%;
        border-radius: 12px;
        font-weight: 600;
        padding: 0.65rem 1rem;
        background-color: #8D6E63;
        color: #FFFFFF;
        border: none;
        transition: all 0.2s ease;
    }
    .stButton > button:hover, .stDownloadButton > button:hover {
        background-color: #6D4C41;
        color: #FFFFFF;
        transform: translateY(-1px);
    }
    [data-testid="stMetric"] {
        background-color: #FAF6F3;
        border: 1px solid #EBDAD3;
        border-radius: 12px;
        padding: 12px 16px;
    }
    .popup-message-box {
        background: linear-gradient(135deg, #FFFDFB 0%, #FDF2F0 100%);
        border: 2px dashed #C8A297;
        border-radius: 16px;
        padding: 1.8rem;
        text-align: center;
        margin: 0.8rem 0 1.2rem 0;
    }
    .popup-text {
        font-size: 1.35rem;
        font-weight: 700;
        color: #4A3228;
        word-wrap: break-word;
    }
</style>
""", unsafe_allow_html=True)

# 3. Fungsi Helper Kriptografi Lanjutan (SHA-256 + Hybrid XOR + Time-Lock)
def derive_key_letters(raw_key: str) -> str:
    """Turunkan kunci huruf A-Z dari hash SHA-256 agar konsisten dengan Vigenère."""
    digest = hashlib.sha256(raw_key.strip().lower().encode("utf-8")).digest()
    return "".join(chr(65 + (b % 26)) for b in digest[:16])

def xor_transform(text: str, raw_key: str) -> str:
    """Lapis tambahan Hybrid XOR berbasis SHA-256 agar kebal analisis frekuensi."""
    key_bytes = hashlib.sha256(raw_key.strip().lower().encode("utf-8")).digest()
    text_bytes = text.encode("utf-8")
    xored = bytes([b ^ key_bytes[i % len(key_bytes)] for i, b in enumerate(text_bytes)])
    return base64.urlsafe_b64encode(xored).decode("ascii")

def xor_reverse(b64_text: str, raw_key: str) -> str:
    """Balikkan proses Hybrid XOR."""
    key_bytes = hashlib.sha256(raw_key.strip().lower().encode("utf-8")).digest()
    xored = base64.urlsafe_b64decode(b64_text.encode("ascii"))
    orig_bytes = bytes([b ^ key_bytes[i % len(key_bytes)] for i, b in enumerate(xored)])
    return orig_bytes.decode("utf-8")

def compute_integrity_hash(data: str) -> str:
    """Sidik jari digital SHA-256 (10 hex char) untuk deteksi manipulasi (tamper-proof)."""
    return hashlib.sha256(data.encode("utf-8")).hexdigest()[:10]

def pack_payload(plaintext: str, raw_key: str, hint: str, unlock_date_str: str) -> tuple[str, str]:
    """
    Enkripsi berlapis:
    1) Vigenère Cipher (menggunakan kunci turunan SHA-256)
    2) Hybrid XOR (berbasis SHA-256)
    3) Tambahkan Metadata: hint | unlock_date | tamper-proof SHA-256 hash
    """
    vig_key = derive_key_letters(raw_key)
    vig_cipher = encrypt_vigenere(plaintext, vig_key)
    hybrid_cipher = xor_transform(vig_cipher, raw_key)
    sig = compute_integrity_hash(f"{hybrid_cipher}|{hint}|{unlock_date_str}")

    # Format aman URL & ASCII untuk LSB + QR
    hint_b64 = base64.urlsafe_b64encode(hint.encode("utf-8")).decode("ascii") if hint else "NONE"
    packed = f"{hybrid_cipher}~{hint_b64}~{unlock_date_str}~{sig}"
    return packed, vig_cipher

def unpack_and_verify(packed: str) -> dict:
    """Pisahkan payload dan verifikasi integritas SHA-256."""
    parts = packed.split("~")
    if len(parts) != 4:
        raise ValueError("Format payload tidak valid atau gambar bukan hasil Secret Message Bouquet.")
    hybrid_cipher, hint_b64, unlock_date_str, sig = parts
    hint = "" if hint_b64 == "NONE" else base64.urlsafe_b64decode(hint_b64.encode("ascii")).decode("utf-8")
    expected_sig = compute_integrity_hash(f"{hybrid_cipher}|{hint}|{unlock_date_str}")
    is_valid = (sig == expected_sig)
    return {
        "hybrid_cipher": hybrid_cipher,
        "hint": hint,
        "unlock_date": unlock_date_str,
        "sig": sig,
        "is_valid": is_valid
    }

def decrypt_payload(hybrid_cipher: str, raw_key: str) -> tuple[str, str]:
    vig_cipher = xor_reverse(hybrid_cipher, raw_key)
    vig_key = derive_key_letters(raw_key)
    plaintext = decrypt_vigenere(vig_cipher, vig_key)
    return plaintext, vig_cipher

def attach_qr_for_print(base_img: Image.Image, scan_url: str) -> Image.Image:
    card = base_img.copy().convert("RGB")
    qr = qrcode.QRCode(box_size=4, border=2)
    qr.add_data(scan_url)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="#3E2723", back_color="#FFFFFF").convert("RGB")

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
        outline="#D7C3BA",
        width=2
    )
    card.paste(qr_img, (pos_x, pos_y))
    return card

# 4. Pop-Up Modal untuk Menampilkan Pesan
@st.dialog("💌 Pesan Rahasia Terbuka!", width="small")
def show_secret_popup(plaintext: str, vig_cipher: str, integrity_hash: str):
    st.balloons()
    st.markdown(f"""
    <div class="popup-message-box">
        <div style="font-size:0.82rem; color:#8D6E63; font-weight:700; margin-bottom:8px;">
            ✅ INTEGRITAS TERVERIFIKASI (SHA-256)
        </div>
        <div class="popup-text">{plaintext}</div>
    </div>
    """, unsafe_allow_html=True)
    with st.expander("Lihat Detail Keamanan"):
        st.caption(f"**Tamper-Proof Hash (SHA-256):** `{integrity_hash}`")
        st.caption("**Ciphertext Vigenère (sebelum XOR):**")
        st.code(vig_cipher, language="text")
    if st.button("Tutup Pesan"):
        st.rerun()

# 5. Header Utama
st.markdown("""
<div class="hero-card">
    <div class="hero-title">💐 Secret Message Bouquet</div>
    <div class="hero-sub">
        Kriptografi Hibrida &amp; Steganografi Kartu Ucapan Digital / Cetak
    </div>
    <div class="badge-row">
        <span class="badge">Vigenère + Hybrid XOR</span>
        <span class="badge">LSB 24-bit</span>
        <span class="badge">Pertanyaan Kunci (KBA)</span>
        <span class="badge">SHA-256 Tamper-Proof</span>
        <span class="badge">Time-Lock</span>
        <span class="badge">QR Cetak</span>
    </div>
</div>
""", unsafe_allow_html=True)

# Deteksi apakah penerima datang dari hasil Scan QR Code (?p=...)
query_payload = st.query_params.get("p", "")

# 6. Tabs Utama
tab_sender, tab_receiver = st.tabs(["✉️ Pengirim (Buat Kartu)", "🔓 Penerima (Buka / Scan Kartu)"])

# ==============================================================================
# TAB 1: PENGIRIM
# ==============================================================================
with tab_sender:
    col_form, col_preview = st.columns([1.05, 1], gap="large")

    with col_form:
        st.markdown("### 1. Siapkan Kartu & Keamanan")
        uploaded_cover = st.file_uploader(
            "Unggah Desain Kartu Ucapan (PNG / JPG)",
            type=["png", "jpg", "jpeg"],
            key="cover_uploader"
        )
        plaintext_input = st.text_area(
            "Pesan Rahasia (Plaintext)",
            placeholder="Contoh: HAIIISELAMATANNIV",
            height=85
        )
        hint_input = st.text_input(
            "Pertanyaan Pribadi / Petunjuk Kunci (Opsional - KBA)",
            placeholder="Contoh: Tanggal pertama kali kita ketemu?"
        )
        key_input = st.text_input(
            "Jawaban / Kunci Rahasia",
            type="password",
            placeholder="Contoh: 14FEBRUARI"
        )

        # Fitur Time-Lock
        use_timelock = st.checkbox("⏳ Aktifkan Time-Lock (Pesan baru bisa dibuka tanggal tertentu)")
        unlock_date_str = "OPEN"
        if use_timelock:
            picked_date = st.date_input("Tanggal Boleh Dibuka", value=date.today())
            unlock_date_str = picked_date.strftime("%Y-%m-%d")

        app_url_base = st.text_input(
            "Link Aplikasi Streamlit (Untuk QR Cetak)",
            value="https://secret-message-bouquet.streamlit.app",
            help="Ganti dengan link Streamlit Cloud kamu yang aktif agar QR bisa langsung di-scan dari HP."
        )
        btn_embed = st.button("🔐 Enkripsi Berlapis & Buat Kartu")

    with col_preview:
        st.markdown("### 2. Hasil Kartu & Opsi Unduh")
        if btn_embed:
            if not uploaded_cover or not plaintext_input or not key_input:
                st.warning("Lengkapi gambar kartu, pesan rahasia, dan kunci terlebih dahulu.")
            else:
                try:
                    cover_img = Image.open(uploaded_cover).convert("RGB")
                    packed_payload, vig_cipher = pack_payload(
                        plaintext_input, key_input, hint_input, unlock_date_str
                    )

                    # Sisipkan ke gambar menggunakan LSB
                    stego_img = embed_message(cover_img, packed_payload)

                    # Evaluasi MSE & PSNR
                    mse_val = calculate_mse(cover_img, stego_img)
                    psnr_val = calculate_psnr(cover_img, stego_img)

                    # Buat versi cetak ber-QR Code
                    scan_link = f"{app_url_base.rstrip('/')}/?p={quote(packed_payload)}"
                    printable_img = attach_qr_for_print(cover_img, scan_link)

                    # Tampilkan Metrik
                    m1, m2 = st.columns(2)
                    m1.metric("Nilai MSE", f"{mse_val:.6f}")
                    m2.metric("Nilai PSNR", f"{psnr_val:.2f} dB")

                    sub_dig, sub_prt = st.tabs(["📱 Versi Digital (LSB)", "🖨️ Versi Cetak (QR)"])

                    with sub_dig:
                        st.image(stego_img, caption="Stego-Image PNG (Kirim sebagai Dokumen)", use_container_width=True)
                        buf_stego = io.BytesIO()
                        stego_img.save(buf_stego, format="PNG")
                        st.download_button(
                            "⬇️ Unduh Versi Digital (PNG Lossless)",
                            data=buf_stego.getvalue(),
                            file_name="stego_bouquet_digital.png",
                            mime="image/png"
                        )

                    with sub_prt:
                        st.image(printable_img, caption="Kartu Siap Cetak (Scan QR di HP)", use_container_width=True)
                        buf_print = io.BytesIO()
                        printable_img.save(buf_print, format="PNG")
                        st.download_button(
                            "🖨️ Unduh Versi Cetak (Ber-QR Code)",
                            data=buf_print.getvalue(),
                            file_name="bouquet_print_qr.png",
                            mime="image/png"
                        )

                    with st.expander("Lihat Detail Enkripsi & Integritas"):
                        st.caption("**Ciphertext Vigenère (SHA-256 Key):**")
                        st.code(vig_cipher, language="text")
                        st.caption(f"**Time-Lock:** `{unlock_date_str}`")
                        st.caption(f"**Sidik Jari Hash (SHA-256):** `{packed_payload.split('~')[-1]}`")

                except Exception as e:
                    st.error(f"Terjadi kesalahan: {e}")
        else:
            st.info("Isi form di sebelah kiri lalu klik tombol **Enkripsi Berlapis & Buat Kartu** untuk melihat hasil Stego-Image (Digital) dan Kartu QR (Cetak).")

# ==============================================================================
# TAB 2: PENERIMA (SUPPORT FILE LSB & SCAN QR)
# ==============================================================================
with tab_receiver:
    col_rec_left, col_rec_right = st.columns([1.05, 1], gap="large")

    with col_rec_left:
        # Sumber 1: Dari Scan QR Code
        if query_payload:
            st.success("📱 Kartu terdeteksi dari **Scan QR Code**!")
            try:
                info = unpack_and_verify(query_payload)
                if not info["is_valid"]:
                    st.error("🚨 **PERINGATAN INTEGRITAS:** Data QR ini terindikasi telah diubah/dimodifikasi!")
                else:
                    if info["hint"]:
                        st.markdown(f'<div class="hint-box"><b>❓ Pertanyaan Kunci:</b><br>{info["hint"]}</div>', unsafe_allow_html=True)

                    # Cek Time-Lock
                    locked = False
                    if info["unlock_date"] != "OPEN":
                        target = datetime.strptime(info["unlock_date"], "%Y-%m-%d").date()
                        if date.today() < target:
                            locked = True
                            sisa = (target - date.today()).days
                            st.warning(f"⏳ **Time-Lock Aktif:** Pesan ini baru bisa dibuka tanggal **{info['unlock_date']}** ({sisa} hari lagi).")

                    if not locked:
                        qr_key = st.text_input("Masukkan Jawaban / Kunci Rahasia", type="password", key="qr_key")
                        if st.button("🔓 Buka Pesan (Pop-Up)", key="btn_open_qr"):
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

        # Sumber 2: Dari Upload File Digital PNG (LSB)
        else:
            st.markdown("### 1. Buka dari File Digital (LSB PNG)")
            uploaded_stego = st.file_uploader(
                "Unggah File Stego-Image PNG",
                type=["png"],
                key="stego_uploader"
            )
            lsb_info = None
            if uploaded_stego:
                try:
                    stego_in = Image.open(uploaded_stego).convert("RGB")
                    raw_packed = extract_message(stego_in)
                    lsb_info = unpack_and_verify(raw_packed)

                    if not lsb_info["is_valid"]:
                        st.error("🚨 **PERINGATAN INTEGRITAS:** Gambar atau pesan ini terindikasi telah dimodifikasi!")
                    else:
                        st.success("✅ Gambar asli & integritas **SHA-256 valid**!")
                        if lsb_info["hint"]:
                            st.markdown(f'<div class="hint-box"><b>❓ Pertanyaan Kunci:</b><br>{lsb_info["hint"]}</div>', unsafe_allow_html=True)
                except Exception as e:
                    st.error(f"Gagal mengekstrak pesan LSB: {e}")

            locked_lsb = False
            if lsb_info and lsb_info["is_valid"] and lsb_info["unlock_date"] != "OPEN":
                target = datetime.strptime(lsb_info["unlock_date"], "%Y-%m-%d").date()
                if date.today() < target:
                    locked_lsb = True
                    sisa = (target - date.today()).days
                    st.warning(f"⏳ **Time-Lock Aktif:** Pesan baru bisa dibuka tanggal **{lsb_info['unlock_date']}** ({sisa} hari lagi).")

            if not locked_lsb:
                lsb_key = st.text_input("Masukkan Jawaban / Kunci Rahasia", type="password", key="lsb_key")
                if st.button("🔓 Ekstrak & Tampilkan Pop-Up"):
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
        st.markdown("### 2. Fitur Keamanan yang Aktif")
        st.markdown("""
        <div class="panel-card">
            <p><b>🖨️ Scan QR Code (Kartu Cetak):</b><br>
            Cetak kartu ber-QR lalu tempel di buket fisik. Saat di-scan kamera HP, pertanyaan kunci langsung muncul.</p>
            <p><b>📱 File Digital (Steganografi LSB):</b><br>
            Unggah file <code>.png</code> di panel kiri untuk mengekstrak pesan rahasia dari bit piksel gambar.</p>
            <p><b>🛡️ SHA-256 Tamper-Proof:</b><br>
            Mendeteksi otomatis jika ada 1 karakter saja yang berubah atau dipalsukan di tengah jalan.</p>
            <p><b>⏳ Time-Lock:</b><br>
            Mengunci pesan secara digital hingga tanggal yang ditentukan pengirim.</p>
        </div>
        """, unsafe_allow_html=True)

import streamlit as st
from PIL import Image, ImageDraw
import numpy as np
import cv2
import io
import qrcode
import hashlib
import base64
from datetime import datetime, date
from urllib.parse import quote, urlparse, parse_qs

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

    .stApp {
        background-color: #FAF8FC;
        color: #2E2538;
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    .block-container {
        max-width: 1120px;
        padding-top: 1.5rem;
        padding-bottom: 3rem;
        padding-left: 1.25rem;
        padding-right: 1.25rem;
    }
    h1 a, h2 a, h3 a, h4 a { display: none !important; }
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }

    .florist-hero {
        background: linear-gradient(120deg, #F1EAF8 0%, #FFFFFF 55%, #EBE2F6 100%);
        border: 1px solid #E3D7F0;
        border-radius: 20px;
        padding: 2rem 2rem;
        text-align: center;
        margin-bottom: 1.4rem;
    }
    .florist-eyebrow {
        font-size: 0.72rem;
        letter-spacing: 2.4px;
        text-transform: uppercase;
        color: #7D649E;
        font-weight: 600;
        margin-bottom: 0.45rem;
    }
    .florist-title {
        font-family: 'Playfair Display', serif;
        font-size: 2.3rem;
        font-weight: 600;
        color: #3A2952;
        margin: 0;
        line-height: 1.15;
    }
    .florist-tagline {
        font-family: 'Playfair Display', serif;
        font-style: italic;
        font-size: 1.02rem;
        color: #6B5785;
        margin-top: 0.45rem;
    }
    .feature-strip {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 12px;
        margin-bottom: 1.5rem;
    }
    .feature-item {
        background: #FFFFFF;
        border: 1px solid #EAE1F2;
        border-radius: 14px;
        padding: 0.85rem 0.6rem;
        text-align: center;
    }
    .feature-item-title {
        font-size: 0.76rem;
        font-weight: 700;
        color: #4B3863;
        letter-spacing: 0.3px;
        text-transform: uppercase;
    }
    .feature-item-sub {
        font-size: 0.71rem;
        color: #87769C;
        margin-top: 2px;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        justify-content: center;
        border-bottom: 1px solid #E5DBEE;
        padding-bottom: 6px;
        margin-bottom: 1.3rem;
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
    .stTabs [data-baseweb="tab-highlight"] { display: none; }

    .sec-label {
        font-family: 'Playfair Display', serif;
        font-size: 1.28rem;
        font-weight: 600;
        color: #3A2952;
        margin-bottom: 0.75rem;
    }
    .clean-card {
        background-color: #FFFFFF;
        border: 1px solid #EAE1F2;
        border-radius: 16px;
        padding: 1.25rem 1.4rem;
        margin-bottom: 1rem;
    }
    .clean-card p {
        font-size: 0.87rem;
        line-height: 1.55;
        color: #4A3D59;
        margin-bottom: 0.75rem;
    }
    .clean-card p:last-child { margin-bottom: 0; }
    .divider {
        border: 0;
        border-top: 1px solid #F0E8F6;
        margin: 0.8rem 0;
    }
    .hint-note {
        background-color: #F4EEFA;
        border-left: 3px solid #6E5094;
        border-radius: 8px;
        padding: 0.9rem 1.1rem;
        margin-bottom: 1rem;
        font-size: 0.92rem;
        color: #3A2952;
    }
    .stButton > button, .stDownloadButton > button {
        width: 100%;
        border-radius: 10px;
        font-weight: 600;
        font-size: 0.9rem;
        padding: 0.65rem 1rem;
        background-color: #5E437E;
        color: #FFFFFF;
        border: 1px solid #5E437E;
    }
    .stButton > button:hover, .stDownloadButton > button:hover {
        background-color: #4A3366;
        border-color: #4A3366;
        color: #FFFFFF;
    }
    [data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #EAE1F2;
        border-radius: 12px;
        padding: 10px 14px;
    }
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
        letter-spacing: 1px;
    }
    @media (max-width: 768px) {
        .block-container { padding-top: 1rem; padding-left: 0.85rem; padding-right: 0.85rem; }
        .florist-hero { padding: 1.5rem 1.1rem; border-radius: 16px; }
        .florist-title { font-size: 1.7rem; }
        .feature-strip { grid-template-columns: repeat(2, 1fr); gap: 8px; }
        .stTabs [data-baseweb="tab"] { padding: 8px 12px; font-size: 0.82rem; }
    }
</style>
""", unsafe_allow_html=True)

# 3. Fungsi Helper Kriptografi Lanjutan & Anti-Oracle (Silent Failure)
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

def generate_decoy_text(hybrid_cipher: str, wrong_key: str) -> str:
    """
    Anti-Oracle / Plausible Deniability:
    Jika kunci salah, JANGAN pernah tampilkan error 'Kunci salah'.
    Hasilkan teks acak huruf kapital yang deterministik & mirip panjang pesan asli.
    """
    seed = f"{hybrid_cipher}|{wrong_key.strip().lower()}".encode("utf-8")
    digest = hashlib.sha256(seed).digest()
    target_len = max(12, min(28, len(hybrid_cipher) // 2))
    out = []
    for i in range(target_len):
        h = hashlib.sha256(digest + bytes([i])).digest()
        out.append(chr(65 + (h[0] % 26)))
    return "".join(out)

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
        raise ValueError("Format payload tidak valid atau bukan kartu Secret Message Bouquet.")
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

def decrypt_silent(hybrid_cipher: str, raw_key: str) -> tuple[str, str]:
    """
    Dekripsi tanpa membocorkan kebenaran kunci.
    Selalu mengembalikan (teks_hasil, ciphertext_tampilan).
    """
    try:
        vig_cipher = xor_reverse(hybrid_cipher, raw_key)
        # Validasi apakah hasil XOR adalah huruf kapital A-Z (format Vigenère asli)
        if not vig_cipher.isalpha() or not vig_cipher.isupper():
            decoy = generate_decoy_text(hybrid_cipher, raw_key)
            return decoy, decoy
        vig_key = derive_key_letters(raw_key)
        plaintext = vigenere_decrypt(vig_cipher, vig_key)
        return plaintext, vig_cipher
    except Exception:
        decoy = generate_decoy_text(hybrid_cipher, raw_key)
        return decoy, decoy

def attach_qr_for_print(base_img: Image.Image, scan_url: str) -> Image.Image:
    card = base_img.copy().convert("RGB")
    qr = qrcode.QRCode(box_size=4, border=2)
    qr.add_data(scan_url)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="#3A2952", back_color="#FFFFFF").convert("RGB")

    qr_size = max(120, int(card.width * 0.20))
    qr_img = qr_img.resize((qr_size, qr_size), Image.Resampling.NEAREST)

    margin = 20
    pad = 8
    pos_x = card.width - qr_size - margin
    pos_y = card.height - qr_size - margin

    draw = ImageDraw.Draw(card)
    draw.rounded_rectangle(
        [pos_x - pad, pos_y - pad, pos_x + qr_size + pad, pos_y + qr_size + pad],
        radius=12, fill="#FFFFFF", outline="#DFD2EC", width=2
    )
    card.paste(qr_img, (pos_x, pos_y))
    return card

def decode_qr_from_image(pil_img: Image.Image) -> str | None:
    arr = np.array(pil_img.convert("RGB"))
    bgr = cv2.cvtColor(arr, cv2.COLOR_RGB2BGR)
    detector = cv2.QRCodeDetector()
    data, _, _ = detector.detectAndDecode(bgr)
    if data:
        return data
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    data, _, _ = detector.detectAndDecode(gray)
    return data if data else None

def generate_lsb_diff_map(cover_img: Image.Image, stego_img: Image.Image) -> tuple[Image.Image, int]:
    c_arr = np.array(cover_img.convert("RGB"), dtype=np.uint8)
    s_arr = np.array(stego_img.convert("RGB"), dtype=np.uint8)
    diff = np.abs(c_arr.astype(np.int16) - s_arr.astype(np.int16))
    changed_count = int(np.sum(diff > 0))
    mask = np.any(diff > 0, axis=2)
    vis = np.full(c_arr.shape, 20, dtype=np.uint8)
    vis[mask] = [196, 154, 255]
    return Image.fromarray(vis, mode="RGB"), changed_count

# 4. Pop-Up Modal untuk Menampilkan Pesan (Sama persis baik kunci benar maupun acak!)
@st.dialog("Isi Pesan Kartu", width="small")
def show_secret_popup(display_text: str, cipher_preview: str, integrity_hash: str):
    st.markdown(f"""
    <div class="popup-letter">
        <div class="popup-letter-label">Hasil Ekstraksi &amp; Dekripsi</div>
        <div class="popup-letter-text">{display_text}</div>
    </div>
    """, unsafe_allow_html=True)
    with st.expander("Detail Teknis"):
        st.caption(f"**Hash Integritas (SHA-256):** `{integrity_hash}`")
        st.caption("**Aliran Ciphertext:**")
        st.code(cipher_preview, language="text")
    if st.button("Tutup Kartu"):
        st.rerun()

# 5. Header
st.markdown("""
<div class="florist-hero">
    <div class="florist-eyebrow">Digital &amp; Printable Keepsake</div>
    <h1 class="florist-title">Secret Message Bouquet</h1>
    <div class="florist-tagline">Bunga yang menyimpan kata, hanya terbuka utuh untuk yang tahu kuncinya.</div>
</div>

<div class="feature-strip">
    <div class="feature-item">
        <div class="feature-item-title">Anti-Oracle Key</div>
        <div class="feature-item-sub">Kunci salah → Teks acak</div>
    </div>
    <div class="feature-item">
        <div class="feature-item-title">X-Ray LSB 24-bit</div>
        <div class="feature-item-sub">Inspeksi Piksel &amp; Bit</div>
    </div>
    <div class="feature-item">
        <div class="feature-item-title">Kamera Scan QR</div>
        <div class="feature-item-sub">Kartu Fisik &amp; Cetak</div>
    </div>
    <div class="feature-item">
        <div class="feature-item-title">Keaslian Data</div>
        <div class="feature-item-sub">SHA-256 &amp; Time-Lock</div>
    </div>
</div>
""", unsafe_allow_html=True)

query_payload = st.query_params.get("p", "")

# 6. Tabs Utama
tab_sender, tab_receiver = st.tabs(["Buat Kartu (Pengirim)", "Buka & Scan Kartu (Penerima)"])

# ==============================================================================
# TAB 1: PENGIRIM + LIVE STEGANOGRAPHY & PIXEL INSPECTOR
# ==============================================================================
with tab_sender:
    col_form, col_preview = st.columns([1.02, 1], gap="large")

    with col_form:
        st.markdown('<div class="sec-label">1. Rancang Kartu &amp; Pesan</div>', unsafe_allow_html=True)
        uploaded_cover = st.file_uploader(
            "Unggah Desain Kartu Ucapan (PNG / JPG)",
            type=["png", "jpg", "jpeg"],
            key="cover_uploader"
        )

        # Info kapasitas piksel & LSB muncul otomatis begitu gambar diunggah
        if uploaded_cover:
            tmp_img = Image.open(uploaded_cover).convert("RGB")
            w, h = tmp_img.size
            total_channels = w * h * 3
            max_chars = (total_channels - 32) // 8
            st.caption(
                f"Dimensi: **{w} × {h} px** · Total kanal RGB: **{total_channels:,}** · "
                f"Kapasitas LSB maks: **{max_chars:,} karakter**"
            )

        plaintext_input = st.text_area(
            "Pesan Rahasia",
            placeholder="Contoh: HAIIISELAMATANNIV",
            height=80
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
            help="Ganti dengan link Streamlit Cloud kamu yang aktif agar QR bisa di-scan langsung."
        )
        btn_embed = st.button("Enkripsi & Buat Kartu")

    with col_preview:
        st.markdown('<div class="sec-label">2. Pratinjau &amp; Analisis Steganografi</div>', unsafe_allow_html=True)
        if btn_embed:
            if not uploaded_cover or not plaintext_input or not key_input:
                st.warning("Lengkapi gambar kartu, pesan rahasia, dan kunci terlebih dahulu.")
            else:
                try:
                    cover_img = Image.open(uploaded_cover).convert("RGB")
                    packed_payload, vig_cipher = pack_payload(
                        plaintext_input, key_input, hint_input, unlock_date_str
                    )

                    stego_img = embed_lsb(cover_img, packed_payload)
                    mse_val, psnr_val = calculate_metrics(cover_img, stego_img)

                    payload_bytes = len(packed_payload.encode("utf-8"))
                    total_bits_used = 32 + (payload_bytes * 8)
                    total_channels = cover_img.size[0] * cover_img.size[1] * 3
                    usage_pct = (total_bits_used / total_channels) * 100
                    diff_img, changed_bits = generate_lsb_diff_map(cover_img, stego_img)

                    scan_link = f"{app_url_base.rstrip('/')}/?p={quote(packed_payload)}"
                    printable_img = attach_qr_for_print(cover_img, scan_link)

                    m1, m2, m3, m4 = st.columns(4)
                    m1.metric("MSE", f"{mse_val:.6f}")
                    m2.metric("PSNR", f"{psnr_val:.2f} dB")
                    m3.metric("Bit Terpakai", f"{total_bits_used:,}")
                    m4.metric("Bit Berubah", f"{changed_bits:,}")

                    sub_dig, sub_prt, sub_xray = st.tabs([
                        "Digital (LSB PNG)",
                        "Cetak (QR Code)",
                        "X-Ray Piksel & LSB"
                    ])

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
                        st.image(printable_img, caption="Cetak kartu ini lalu tempel di buket bunga", use_container_width=True)
                        buf_print = io.BytesIO()
                        printable_img.save(buf_print, format="PNG")
                        st.download_button(
                            "Unduh Kartu Cetak (QR)",
                            data=buf_print.getvalue(),
                            file_name="bouquet_print_qr.png",
                            mime="image/png"
                        )

                    with sub_xray:
                        st.image(
                            diff_img,
                            caption=f"Peta X-Ray Bit LSB: {changed_bits:,} kanal berubah dari {total_channels:,} ({usage_pct:.4f}% kapasitas)",
                            use_container_width=True
                        )
                        c_flat = np.array(cover_img, dtype=np.uint8).flatten()
                        s_flat = np.array(stego_img, dtype=np.uint8).flatten()
                        st.markdown("**Sampel Perubahan Piksel & Bit LSB (6 Kanal Pertama):**")
                        sample_rows = []
                        for i in range(6):
                            orig_v, stego_v = int(c_flat[i]), int(s_flat[i])
                            sample_rows.append({
                                "Indeks Kanal": f"#{i}",
                                "Piksel Asli": f"{orig_v} ({format(orig_v, '08b')})",
                                "Piksel Stego": f"{stego_v} ({format(stego_v, '08b')})",
                                "Status Bit": "Berubah" if orig_v != stego_v else "Tetap"
                            })
                        st.dataframe(sample_rows, use_container_width=True, hide_index=True)

                    with st.expander("Detail Kriptografi (Vigenère, XOR, SHA-256)"):
                        st.caption(f"**Header Biner (32-bit panjang {payload_bytes} byte):** `{format(payload_bytes, '032b')}`")
                        st.caption("**Ciphertext Vigenère (Kunci SHA-256):**")
                        st.code(vig_cipher, language="text")
                        st.caption(f"**Hash Integritas SHA-256:** `{packed_payload.split('~')[-1]}`")

                except Exception as e:
                    st.error(f"Terjadi kesalahan: {e}")
        else:
            st.markdown("""
            <div class="clean-card">
                <p>Unggah gambar kartu di panel kiri untuk melihat <b>kapasitas piksel dan batas karakter LSB</b> secara otomatis.</p>
                <hr class="divider">
                <p>Setelah menekan <b>Enkripsi &amp; Buat Kartu</b>, akan muncul:<br>
                • Kartu <b>Digital (PNG)</b> dengan nilai MSE &amp; PSNR<br>
                • Kartu <b>Cetak (QR Code)</b> untuk ditempel di buket fisik<br>
                • <b>Peta X-Ray Bit LSB</b> &amp; tabel perbandingan biner piksel</p>
            </div>
            """, unsafe_allow_html=True)

# ==============================================================================
# TAB 2: PENERIMA (KAMERA SCAN QR + FILE LSB + ANTI-ORACLE SILENT FAILURE)
# ==============================================================================
with tab_receiver:
    col_rec_left, col_rec_right = st.columns([1.05, 1], gap="large")

    with col_rec_left:
        active_payload = query_payload

        if not active_payload:
            mode_buka = st.radio(
                "Pilih Cara Membuka Kartu:",
                ["Kamera Scan QR (Kartu Fisik)", "Unggah File Digital (LSB PNG)"],
                horizontal=True
            )

            # OPSI A: KAMERA SCAN QR
            if mode_buka == "Kamera Scan QR (Kartu Fisik)":
                st.markdown('<div class="sec-label">Arahkan QR Kartu ke Kamera</div>', unsafe_allow_html=True)
                cam_photo = st.camera_input("Foto QR Code pada kartu ucapan buket")
                if cam_photo is not None:
                    cam_img = Image.open(cam_photo)
                    qr_text = decode_qr_from_image(cam_img)
                    if not qr_text:
                        st.warning("QR Code belum terbaca. Pastikan QR berada di tengah, terang, dan tidak buram lalu foto ulang.")
                    else:
                        if "?p=" in qr_text:
                            parsed = urlparse(qr_text)
                            qs = parse_qs(parsed.query)
                            active_payload = qs.get("p", [""])[0]
                        else:
                            active_payload = qr_text
                        st.success("QR Code berhasil dipindai!")

            # OPSI B: UPLOAD FILE PNG LSB
            else:
                st.markdown('<div class="sec-label">Unggah File Stego-Image PNG</div>', unsafe_allow_html=True)
                uploaded_stego = st.file_uploader(
                    "Unggah Kartu Stego-Image PNG",
                    type=["png"],
                    key="stego_uploader"
                )
                if uploaded_stego:
                    try:
                        stego_in = Image.open(uploaded_stego).convert("RGB")
                        active_payload = extract_lsb(stego_in)
                    except Exception as e:
                        st.error(f"Gagal mengekstrak data dari gambar: {e}")

        # Jika payload berhasil didapat (dari URL QR, Kamera, atau LSB PNG)
        if active_payload:
            try:
                info = unpack_and_verify(active_payload)
                if not info["is_valid"]:
                    st.error("Peringatan Integritas: Data pada kartu terindikasi telah diubah.")
                else:
                    st.success("Integritas kartu terverifikasi (SHA-256).")
                    if info["hint"]:
                        st.markdown(
                            f'<div class="hint-note"><b>Pertanyaan Kunci:</b><br>{info["hint"]}</div>',
                            unsafe_allow_html=True
                        )

                    locked = False
                    if info["unlock_date"] != "OPEN":
                        target = datetime.strptime(info["unlock_date"], "%Y-%m-%d").date()
                        if date.today() < target:
                            locked = True
                            sisa = (target - date.today()).days
                            st.warning(f"Time-Lock aktif. Pesan baru dapat dibuka pada {info['unlock_date']} ({sisa} hari lagi).")

                    if not locked:
                        rec_key = st.text_input("Jawaban / Kunci Rahasia", type="password", key="rec_key_input")
                        if st.button("Buka Pesan Rahasia"):
                            if not rec_key:
                                st.warning("Masukkan kata kunci terlebih dahulu.")
                            else:
                                # Silent Failure: Jika kunci salah, tampilkan teks acak di dalam pop-up yang sama!
                                result_text, cipher_view = decrypt_silent(info["hybrid_cipher"], rec_key)
                                show_secret_popup(result_text, cipher_view, info["sig"])
            except Exception as e:
                st.error(f"Format data kartu tidak dapat dibaca: {e}")

    with col_rec_right:
        st.markdown('<div class="sec-label">Keamanan &amp; Cara Kerja</div>', unsafe_allow_html=True)
        st.markdown("""
        <div class="clean-card">
            <p><b>Proteksi Anti-Oracle (Silent Failure)</b><br>
            Sistem <b>tidak pernah</b> menampilkan notifikasi <i>"Kunci salah"</i>. Jika kata kunci yang dimasukkan keliru, pop-up tetap terbuka namun menampilkan rangkaian karakter acak untuk mencegah penyerang menebak kunci.</p>
            <hr class="divider">
            <p><b>Kamera Scan QR (Kartu Fisik)</b><br>
            Gunakan opsi kamera di panel kiri untuk memindai QR Code pada kartu buket fisik secara langsung melalui browser HP atau laptop.</p>
            <hr class="divider">
            <p><b>File Digital (LSB PNG)</b><br>
            Unggah file <code>.png</code> untuk mengekstrak bit tersembunyi dan memverifikasi sidik jari SHA-256.</p>
        </div>
        """, unsafe_allow_html=True)

import streamlit as st
import streamlit.components.v1 as components
from PIL import Image, ImageDraw
import numpy as np
import cv2
import io
import qrcode
import hashlib
import base64
from datetime import datetime, date
from urllib.parse import quote

# Import modul asli kamu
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

# 2. Custom CSS Editorial Florist — Rapi, Proporsional & Responsif
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,500;0,600;0,700;1,500&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

    .stApp {
        background-color: #FAF8FC;
        color: #2E2538;
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    .block-container {
        max-width: 1080px;
        padding-top: 1.2rem;
        padding-bottom: 3rem;
        padding-left: 1.25rem;
        padding-right: 1.25rem;
    }
    h1 a, h2 a, h3 a, h4 a { display: none !important; }
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }

    /* Hero Banner */
    .florist-hero {
        background: linear-gradient(125deg, #F0E8F8 0%, #FFFFFF 55%, #E9DFF5 100%);
        border: 1px solid #E2D5F0;
        border-radius: 20px;
        padding: 1.8rem 2rem;
        text-align: center;
        margin-bottom: 1.2rem;
        box-shadow: 0 4px 18px rgba(94, 67, 126, 0.04);
    }
    .florist-eyebrow {
        font-size: 0.7rem;
        letter-spacing: 2.6px;
        text-transform: uppercase;
        color: #7D649E;
        font-weight: 700;
        margin-bottom: 0.35rem;
    }
    .florist-title {
        font-family: 'Playfair Display', serif;
        font-size: 2.25rem;
        font-weight: 600;
        color: #3A2952;
        margin: 0;
        line-height: 1.15;
    }
    .florist-tagline {
        font-family: 'Playfair Display', serif;
        font-style: italic;
        font-size: 1rem;
        color: #6B5785;
        margin-top: 0.4rem;
    }

    /* Strip 4 Fitur Sejajar */
    .feature-strip {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 12px;
        margin-bottom: 1.3rem;
    }
    .feature-item {
        background: #FFFFFF;
        border: 1px solid #EAE1F2;
        border-radius: 14px;
        padding: 0.8rem 0.6rem;
        text-align: center;
        box-shadow: 0 2px 8px rgba(94, 67, 126, 0.03);
    }
    .feature-item-title {
        font-size: 0.74rem;
        font-weight: 700;
        color: #4B3863;
        letter-spacing: 0.4px;
        text-transform: uppercase;
    }
    .feature-item-sub {
        font-size: 0.71rem;
        color: #87769C;
        margin-top: 2px;
    }

    /* Styling Card Container Bawaan Streamlit */
    [data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #FFFFFF;
        border: 1px solid #E8DEF2 !important;
        border-radius: 18px !important;
        padding: 1.35rem 1.45rem !important;
        box-shadow: 0 4px 16px rgba(94, 67, 126, 0.04);
    }

    /* Tabs Rapi & Tengah */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        justify-content: center;
        border-bottom: 1px solid #E5DBEE;
        padding-bottom: 8px;
        margin-bottom: 1.3rem;
    }
    .stTabs [data-baseweb="tab"] {
        background-color: #F3EDF8;
        border-radius: 10px;
        padding: 9px 22px;
        font-size: 0.88rem;
        font-weight: 600;
        color: #5D4778;
        border: none;
    }
    .stTabs [aria-selected="true"] {
        background-color: #5E437E !important;
        color: #FFFFFF !important;
    }
    .stTabs [data-baseweb="tab-highlight"] { display: none; }

    /* Heading di Dalam Card */
    .card-title {
        font-family: 'Playfair Display', serif;
        font-size: 1.25rem;
        font-weight: 600;
        color: #3A2952;
        margin-bottom: 0.25rem;
    }
    .card-subtitle {
        font-size: 0.82rem;
        color: #827099;
        margin-bottom: 1rem;
    }

    /* Full-Width Buttons */
    div.stButton > button, div.stDownloadButton > button {
        width: 100% !important;
        border-radius: 11px !important;
        font-weight: 600 !important;
        font-size: 0.9rem !important;
        padding: 0.68rem 1.2rem !important;
        background-color: #5E437E !important;
        color: #FFFFFF !important;
        border: none !important;
        transition: all 0.2s ease !important;
    }
    div.stButton > button:hover, div.stDownloadButton > button:hover {
        background-color: #493265 !important;
        transform: translateY(-1px);
    }

    /* Hint Box */
    .hint-note {
        background-color: #F4EEFA;
        border-left: 3px solid #6E5094;
        border-radius: 8px;
        padding: 0.85rem 1rem;
        margin: 0.7rem 0 1rem 0;
        font-size: 0.9rem;
        color: #3A2952;
    }

    /* Metric Box */
    [data-testid="stMetric"] {
        background-color: #FAF8FC;
        border: 1px solid #EAE1F2;
        border-radius: 12px;
        padding: 10px 12px;
    }

    /* Animasi Pop-Up Surat */
    @keyframes letterReveal {
        0% {
            opacity: 0;
            transform: translateY(18px) scale(0.95);
        }
        100% {
            opacity: 1;
            transform: translateY(0) scale(1);
        }
    }
    @keyframes softGlow {
        0%, 100% { box-shadow: 0 0 0 0 rgba(125, 100, 158, 0.22); }
        50% { box-shadow: 0 0 22px 4px rgba(125, 100, 158, 0.30); }
    }
    .popup-letter {
        background: linear-gradient(145deg, #FFFFFF 0%, #F6F1FC 100%);
        border: 1px solid #DFD2EC;
        border-radius: 16px;
        padding: 2rem 1.4rem;
        text-align: center;
        margin: 0.5rem 0 1.2rem 0;
        animation: letterReveal 0.65s cubic-bezier(0.22, 1, 0.36, 1) forwards, softGlow 2.8s ease-in-out infinite;
    }
    .popup-letter-icon {
        font-size: 1.8rem;
        margin-bottom: 0.4rem;
    }
    .popup-letter-label {
        font-size: 0.7rem;
        letter-spacing: 2.2px;
        text-transform: uppercase;
        color: #7D649E;
        font-weight: 700;
        margin-bottom: 0.75rem;
    }
    .popup-letter-text {
        font-family: 'Playfair Display', serif;
        font-size: 1.5rem;
        font-weight: 600;
        color: #3A2952;
        word-wrap: break-word;
        line-height: 1.4;
        letter-spacing: 0.8px;
    }

    @media (max-width: 768px) {
        .block-container { padding-top: 0.9rem; padding-left: 0.8rem; padding-right: 0.8rem; }
        .florist-hero { padding: 1.4rem 1rem; border-radius: 16px; }
        .florist-title { font-size: 1.65rem; }
        .feature-strip { grid-template-columns: repeat(2, 1fr); gap: 8px; }
        .stTabs [data-baseweb="tab"] { padding: 8px 12px; font-size: 0.8rem; }
        [data-testid="stVerticalBlockBorderWrapper"] { padding: 1rem !important; }
    }
</style>
""", unsafe_allow_html=True)

# 3. Fungsi Efek Suara Lonceng / Chime Lembut (Web Audio API - tanpa file mp3)
def play_chime_sound():
    sound_html = """
    <script>
    (function() {
        try {
            const AudioCtx = window.AudioContext || window.webkitAudioContext;
            if (!AudioCtx) return;
            const ctx = new AudioCtx();
            const now = ctx.currentTime;
            // Nada arpeggio lembut (C5 -> E5 -> G5 -> C6)
            const notes = [523.25, 659.25, 783.99, 1046.50];
            notes.forEach((freq, idx) => {
                const osc = ctx.createOscillator();
                const gain = ctx.createGain();
                osc.type = 'sine';
                osc.frequency.setValueAtTime(freq, now + idx * 0.11);
                gain.gain.setValueAtTime(0.0001, now + idx * 0.11);
                gain.gain.exponentialRampToValueAtTime(0.14, now + idx * 0.11 + 0.04);
                gain.gain.exponentialRampToValueAtTime(0.0001, now + idx * 0.11 + 0.75);
                osc.connect(gain);
                gain.connect(ctx.destination);
                osc.start(now + idx * 0.11);
                osc.stop(now + idx * 0.11 + 0.8);
            });
        } catch (e) {}
    })();
    </script>
    """
    components.html(sound_html, height=0, width=0)

# 4. Helper Kriptografi & Anti-Oracle (Silent Failure di belakang layar)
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
    try:
        vig_cipher = xor_reverse(hybrid_cipher, raw_key)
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

def generate_lsb_diff_map(cover_img: Image.Image, stego_img: Image.Image) -> tuple[Image.Image, int]:
    c_arr = np.array(cover_img.convert("RGB"), dtype=np.uint8)
    s_arr = np.array(stego_img.convert("RGB"), dtype=np.uint8)
    diff = np.abs(c_arr.astype(np.int16) - s_arr.astype(np.int16))
    changed_count = int(np.sum(diff > 0))
    mask = np.any(diff > 0, axis=2)
    vis = np.full(c_arr.shape, 20, dtype=np.uint8)
    vis[mask] = [196, 154, 255]
    return Image.fromarray(vis, mode="RGB"), changed_count

# 5. Pop-Up Modal dengan Animasi + Efek Suara + Balon
@st.dialog("Isi Pesan Kartu", width="small")
def show_secret_popup(display_text: str, cipher_preview: str, integrity_hash: str):
    st.balloons()
    play_chime_sound()
    st.markdown(f"""
    <div class="popup-letter">
        <div class="popup-letter-icon">✿</div>
        <div class="popup-letter-label">Pesan Terbuka</div>
        <div class="popup-letter-text">{display_text}</div>
    </div>
    """, unsafe_allow_html=True)
    with st.expander("Detail Kriptografi & Integritas"):
        st.caption(f"**Hash Integritas (SHA-256):** `{integrity_hash}`")
        st.caption("**Aliran Ciphertext:**")
        st.code(cipher_preview, language="text")
    if st.button("Tutup Kartu"):
        st.rerun()

# 6. Header
st.markdown("""
<div class="florist-hero">
    <div class="florist-eyebrow">Digital &amp; Printable Keepsake</div>
    <h1 class="florist-title">Secret Message Bouquet</h1>
    <div class="florist-tagline">Bunga yang menyimpan kata, hanya terbuka utuh untuk yang tahu kuncinya.</div>
</div>

<div class="feature-strip">
    <div class="feature-item">
        <div class="feature-item-title">Enkripsi Hibrida</div>
        <div class="feature-item-sub">Vigenère &amp; XOR</div>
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

# 7. Auto-Switch Tab: Jika dibuka dari link scan QR (?p=...), Tab Penerima langsung tampil pertama
if query_payload:
    tab_receiver, tab_sender = st.tabs(["Buka & Scan Kartu (Penerima)", "Buat Kartu (Pengirim)"])
else:
    tab_sender, tab_receiver = st.tabs(["Buat Kartu (Pengirim)", "Buka & Scan Kartu (Penerima)"])

# ==============================================================================
# TAB 1: PENGIRIM
# ==============================================================================
with tab_sender:
    col_form, col_preview = st.columns([1.05, 1], gap="medium")

    with col_form:
        with st.container(border=True):
            st.markdown('<div class="card-title">1. Rancang Kartu &amp; Pesan</div>', unsafe_allow_html=True)
            st.markdown('<div class="card-subtitle">Unggah desain kartu, tulis pesan rahasia, dan atur kunci.</div>', unsafe_allow_html=True)

            uploaded_cover = st.file_uploader(
                "Desain Kartu Ucapan (PNG / JPG)",
                type=["png", "jpg", "jpeg"],
                key="cover_uploader"
            )

            if uploaded_cover:
                tmp_img = Image.open(uploaded_cover).convert("RGB")
                w, h = tmp_img.size
                total_channels = w * h * 3
                max_chars = (total_channels - 32) // 8
                st.info(
                    f"**Info Citra:** {w} × {h} px · Total kanal RGB: **{total_channels:,}** · "
                    f"Kapasitas LSB maks: **{max_chars:,} karakter**"
                )

            plaintext_input = st.text_area(
                "Pesan Rahasia",
                placeholder="Contoh: HAIIISELAMATANNIV",
                height=80
            )

            c_hint, c_key = st.columns(2)
            with c_hint:
                hint_input = st.text_input(
                    "Pertanyaan Kunci (Opsional)",
                    placeholder="Tanggal ketemu?"
                )
            with c_key:
                key_input = st.text_input(
                    "Jawaban / Kunci Rahasia",
                    type="password",
                    placeholder="Kata kunci"
                )

            use_timelock = st.checkbox("Aktifkan Time-Lock (buka pada tanggal tertentu)")
            unlock_date_str = "OPEN"
            if use_timelock:
                picked_date = st.date_input("Tanggal Boleh Dibuka", value=date.today())
                unlock_date_str = picked_date.strftime("%Y-%m-%d")

            app_url_base = st.text_input(
                "Tautan Aplikasi (Untuk QR Cetak)",
                value="https://app-message-bouquet-dxbyrj4vx6gzivf7e8ko89.streamlit.app",
                help="Link Streamlit Cloud kamu agar QR bisa langsung di-scan."
            )
            btn_embed = st.button("Enkripsi & Buat Kartu")

    with col_preview:
        with st.container(border=True):
            st.markdown('<div class="card-title">2. Pratinjau &amp; Analisis Steganografi</div>', unsafe_allow_html=True)
            st.markdown('<div class="card-subtitle">Hasil kartu digital, kartu QR cetak, serta peta bit LSB.</div>', unsafe_allow_html=True)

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

                        m1, m2 = st.columns(2)
                        m1.metric("Nilai MSE", f"{mse_val:.6f}")
                        m2.metric("Nilai PSNR", f"{psnr_val:.2f} dB")
                        m3, m4 = st.columns(2)
                        m3.metric("Bit Terpakai", f"{total_bits_used:,}")
                        m4.metric("Bit Berubah", f"{changed_bits:,}")

                        sub_dig, sub_prt, sub_xray = st.tabs([
                            "Digital (PNG)",
                            "Cetak (QR)",
                            "X-Ray LSB"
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
                                caption=f"Peta X-Ray Bit LSB: {changed_bits:,} kanal berubah dari {total_channels:,} ({usage_pct:.4f}%)",
                                use_container_width=True
                            )
                            c_flat = np.array(cover_img, dtype=np.uint8).flatten()
                            s_flat = np.array(stego_img, dtype=np.uint8).flatten()
                            sample_rows = []
                            for i in range(6):
                                orig_v, stego_v = int(c_flat[i]), int(s_flat[i])
                                sample_rows.append({
                                    "Kanal": f"#{i}",
                                    "Asli": f"{orig_v} ({format(orig_v, '08b')})",
                                    "Stego": f"{stego_v} ({format(stego_v, '08b')})",
                                    "Status": "Berubah" if orig_v != stego_v else "Tetap"
                                })
                            st.dataframe(sample_rows, use_container_width=True, hide_index=True)

                        with st.expander("Detail Kriptografi (Vigenère, XOR, SHA-256)"):
                            st.caption(f"**Header Biner (32-bit):** `{format(payload_bytes, '032b')}`")
                            st.caption("**Ciphertext Vigenère:**")
                            st.code(vig_cipher, language="text")
                            st.caption(f"**Hash SHA-256:** `{packed_payload.split('~')[-1]}`")

                    except Exception as e:
                        st.error(f"Terjadi kesalahan: {e}")
            else:
                if uploaded_cover:
                    st.image(uploaded_cover, caption="Pratinjau desain kartu kamu", use_container_width=True)
                else:
                    st.markdown("""
                    <div style="background:#FAF8FC; border:1px dashed #DFD2EC; border-radius:14px; padding:2.5rem 1.2rem; text-align:center; color:#7D649E;">
                        <div style="font-size:1.8rem; margin-bottom:0.4rem;">✿</div>
                        <div style="font-weight:600; color:#4B3863;">Belum ada kartu yang dibuat</div>
                        <div style="font-size:0.82rem; margin-top:0.35rem;">
                            Unggah gambar kartu di kiri lalu klik <b>Enkripsi &amp; Buat Kartu</b> untuk melihat hasil steganografi, QR cetak, dan X-Ray bit LSB.
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

# ==============================================================================
# TAB 2: PENERIMA
# ==============================================================================
with tab_receiver:
    col_rec_left, col_rec_right = st.columns([1.05, 1], gap="medium")

    with col_rec_left:
        with st.container(border=True):
            st.markdown('<div class="card-title">Buka Kartu Ucapan</div>', unsafe_allow_html=True)
            st.markdown('<div class="card-subtitle">Scan QR kartu fisik lewat kamera atau unggah file digital PNG.</div>', unsafe_allow_html=True)

            active_payload = query_payload

            if not active_payload:
                mode_buka = st.radio(
                    "Pilih metode:",
                    ["Unggah File Digital (LSB PNG)", "Kamera Scan QR (Kartu Fisik)"],
                    horizontal=True
                )

                if mode_buka == "Kamera Scan QR (Kartu Fisik)":
                    aktifkan_kamera = st.toggle("Buka Kamera untuk Scan QR", value=False)
                    if aktifkan_kamera:
                        live_qr_html = """
                        <div style="text-align:center; font-family:'Plus Jakarta Sans',sans-serif;">
                            <div id="qr-reader" style="width:100%; max-width:420px; margin:0 auto; border-radius:14px; overflow:hidden; border:2px solid #DFD2EC;"></div>
                            <p id="qr-status" style="font-size:0.86rem; color:#6B5785; margin-top:10px; font-weight:600;">
                                Arahkan kamera ke QR Code kartu ucapan...
                            </p>
                            <a id="qr-open-btn" href="#" target="_top"
                               style="display:none; margin-top:10px; padding:12px 20px; background:#5E437E; color:#FFFFFF;
                                      text-decoration:none; border-radius:10px; font-weight:700; font-size:0.9rem;">
                                Kartu Terbaca — Masukkan Kunci Sekarang
                            </a>
                        </div>
                        <script src="https://unpkg.com/html5-qrcode@2.3.8/html5-qrcode.min.js"></script>
                        <script>
                        (function() {
                            const statusEl = document.getElementById("qr-status");
                            const openBtn = document.getElementById("qr-open-btn");
                            let alreadyScanned = false;
                            const html5QrCode = new Html5Qrcode("qr-reader");
                            html5QrCode.start(
                                { facingMode: "environment" },
                                { fps: 10, qrbox: { width: 220, height: 220 } },
                                (decodedText) => {
                                    if (alreadyScanned) return;
                                    alreadyScanned = true;
                                    html5QrCode.stop().catch(() => {});

                                    statusEl.innerText = "Kartu berhasil terbaca! Klik tombol di bawah jika belum terbuka otomatis.";
                                    openBtn.href = decodedText;
                                    openBtn.style.display = "inline-block";

                                    try {
                                        openBtn.click();
                                    } catch (e) {}
                                },
                                () => {}
                            ).catch((err) => {
                                statusEl.innerText = "Kamera tidak dapat diakses: " + err;
                            });
                        })();
                        </script>
                        """
                        components.html(live_qr_html, height=380)
                    else:
                        st.info("Kamera sedang nonaktif. Nyalakan tombol **Buka Kamera untuk Scan QR** di atas saat ingin memindai kartu fisik.")
                else:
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
                                    result_text, cipher_view = decrypt_silent(info["hybrid_cipher"], rec_key)
                                    show_secret_popup(result_text, cipher_view, info["sig"])
                except Exception as e:
                    st.error(f"Format data kartu tidak dapat dibaca: {e}")

    with col_rec_right:
        with st.container(border=True):
            st.markdown('<div class="card-title">Panduan Membuka Kartu</div>', unsafe_allow_html=True)
            st.markdown('<div class="card-subtitle">Ikuti langkah berikut untuk melihat isi pesan pada buket.</div>', unsafe_allow_html=True)
            st.markdown("""
            **Kamera Scan QR (Kartu Fisik)**  
            Arahkan kamera HP atau laptop ke QR Code pada kartu buket fisik. Pastikan pencahayaan cukup dan gambar tidak buram.

            ---
            **File Digital (LSB PNG)**  
            Unggah file `.png` asli yang kamu terima (bukan hasil screenshot atau foto ulang) agar data di dalam kartu tetap terbaca utuh.

            ---
            **Kunci Rahasia**  
            Masukkan kata kunci atau jawaban dari pertanyaan yang tertera, lalu tekan **Buka Pesan Rahasia**.
            """)

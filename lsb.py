import numpy as np
from PIL import Image

def _text_to_bits(text: str) -> str:
    """Mengubah teks menjadi string biner dengan 32-bit header panjang pesan."""
    data_bytes = text.encode('utf-8')
    length = len(data_bytes)
    header_bits = format(length, '032b')  # 32 bit untuk menyimpan panjang byte pesan
    payload_bits = ''.join(format(byte, '08b') for byte in data_bytes)
    return header_bits + payload_bits

def embed_lsb(image: Image.Image, secret_text: str) -> Image.Image:
    """Menyisipkan teks ciphertext ke dalam bit LSB citra RGB 24-bit."""
    rgb_image = image.convert('RGB')
    img_array = np.array(rgb_image, dtype=np.uint8)
    flat_pixels = img_array.flatten()

    bits = _text_to_bits(secret_text)
    total_bits = len(bits)

    if total_bits > len(flat_pixels):
        max_chars = (len(flat_pixels) - 32) // 8
        raise ValueError(
            f"Pesan terlalu panjang untuk gambar ini! Maksimal {max_chars} karakter."
        )

    # Ubah bit paling kanan (LSB ke-0)
    bit_array = np.array([int(b) for b in bits], dtype=np.uint8)
    flat_pixels[:total_bits] = (flat_pixels[:total_bits] & 0xFE) | bit_array

    stego_array = flat_pixels.reshape(img_array.shape)
    return Image.fromarray(stego_array, mode='RGB')

def extract_lsb(stego_image: Image.Image) -> str:
    """Mengekstrak teks ciphertext dari bit LSB citra PNG."""
    rgb_image = stego_image.convert('RGB')
    img_array = np.array(rgb_image, dtype=np.uint8)
    flat_pixels = img_array.flatten()

    if len(flat_pixels) < 32:
        raise ValueError("Citra tidak valid atau terlalu kecil.")

    # Baca 32-bit header panjang pesan
    header_bits = ''.join(str(b) for b in (flat_pixels[:32] & 1))
    msg_length = int(header_bits, 2)

    total_payload_bits = msg_length * 8
    if msg_length <= 0 or (32 + total_payload_bits) > len(flat_pixels):
        raise ValueError("Tidak ditemukan pesan rahasia yang valid di dalam gambar ini.")

    # Baca bit ciphertext
    payload_bits = flat_pixels[32:32 + total_payload_bits] & 1
    chars = bytearray()
    for i in range(0, total_payload_bits, 8):
        byte_str = ''.join(str(b) for b in payload_bits[i:i+8])
        chars.append(int(byte_str, 2))

    try:
        return chars.decode('utf-8')
    except UnicodeDecodeError:
        raise ValueError("Data bit rusak (kemungkinan gambar pernah terkompresi JPG/resize).")
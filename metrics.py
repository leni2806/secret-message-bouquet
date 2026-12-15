import numpy as np
from PIL import Image

def calculate_metrics(cover_img: Image.Image, stego_img: Image.Image) -> tuple[float, float]:
    """Menghitung Mean Squared Error (MSE) dan Peak Signal-to-Noise Ratio (PSNR)."""
    arr1 = np.array(cover_img.convert('RGB'), dtype=np.float64)
    arr2 = np.array(stego_img.convert('RGB'), dtype=np.float64)

    mse = np.mean((arr1 - arr2) ** 2)
    if mse == 0:
        return 0.0, float('inf')

    max_pixel = 255.0
    psnr = 10 * np.log10((max_pixel ** 2) / mse)
    return float(mse), float(psnr)
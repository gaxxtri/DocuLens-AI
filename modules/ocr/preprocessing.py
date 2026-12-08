import cv2
import numpy as np


def preprocess_image(image: np.ndarray, grayscale: bool = True,
                     threshold: bool = True, denoise: bool = True,
                     adaptive_threshold: bool = False,
                     upscale: float = 1.0) -> np.ndarray:
    if upscale <= 0:
        raise ValueError("Upscale factor must be positive")
    if image is None or image.size == 0:
        raise ValueError("Image cannot be empty")
    processed = image.copy()
    if processed.ndim == 3 and processed.shape[2] == 4:
        processed = cv2.cvtColor(processed, cv2.COLOR_RGBA2RGB)
    if grayscale:
        if processed.ndim == 3:
            processed = cv2.cvtColor(processed, cv2.COLOR_RGB2GRAY)
    if denoise:
        gray = processed if processed.ndim == 2 else cv2.cvtColor(processed, cv2.COLOR_RGB2GRAY)
        processed = cv2.fastNlMeansDenoising(gray, h=10)
    if upscale != 1.0:
        height, width = processed.shape[:2]
        processed = cv2.resize(
            processed,
            (round(width * upscale), round(height * upscale)),
            interpolation=cv2.INTER_CUBIC if upscale > 1 else cv2.INTER_AREA,
        )
    if threshold:
        if processed.ndim == 3:
            processed = cv2.cvtColor(processed, cv2.COLOR_RGB2GRAY)
        if adaptive_threshold:
            processed = cv2.adaptiveThreshold(
                processed, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                cv2.THRESH_BINARY, 31, 11,
            )
        else:
            processed = cv2.threshold(
                processed, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU
            )[1]
    return processed

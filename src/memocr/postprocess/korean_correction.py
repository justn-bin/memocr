from memocr.postprocess.normalize import normalize_text

_OCR_NOISE_REPLACEMENTS = {
    "ㅤ": " ",
    "ㆍ": ".",
    "，": ",",
    "。": ".",
}


def correct_korean_friendly(text: str) -> tuple[str, int]:
    corrected = text
    count = 0
    for source, target in _OCR_NOISE_REPLACEMENTS.items():
        if source in corrected:
            corrected = corrected.replace(source, target)
            count += 1
    normalized = normalize_text(corrected)
    if normalized != text:
        count += 1
    return normalized, count

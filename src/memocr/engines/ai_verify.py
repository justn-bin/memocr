from typing import Protocol

from memocr.types import OCRPage


class AIVerifier(Protocol):
    def verify_page(self, page: OCRPage) -> str:
        ...


def apply_ai_verification(page: OCRPage, verifier: AIVerifier | None) -> OCRPage:
    if verifier is None:
        return page
    verified = verifier.verify_page(page).strip()
    if verified:
        page.verified_text = verified
        page.final_text = verified
        page.metadata["ai_verified"] = True
    return page

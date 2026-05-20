from memocr.types import OCRPage


def annotate_layout(page: OCRPage) -> OCRPage:
    for block in page.blocks:
        if block.bbox is None:
            block.metadata.setdefault("layout_role", "text")
            continue
        _, y0, _, _ = block.bbox
        role = "heading" if y0 < 120 and len(block.text) < 120 else "paragraph"
        block.metadata.setdefault("layout_role", role)
    page.metadata["layout_annotated"] = True
    return page

from hcommon.imagetext import clean_line, lines_from_parsed


def test_clean_line_drops_model_tokens():
    assert clean_line("</s><s>APTEKA  24<loc_12>") == "APTEKA 24"
    assert clean_line("<pad>   ") == ""


def test_region_result():
    parsed = {"<OCR_WITH_REGION>": {"quad_boxes": [[0] * 8, [0] * 8, [0] * 8], "labels": ["</s>Hotel Nord", "", "ул. Ленина"]}}
    assert lines_from_parsed(parsed) == ["Hotel Nord", "ул. Ленина"]


def test_plain_ocr_result():
    assert lines_from_parsed({"<OCR>": " Bakery  "}, task="<OCR>") == ["Bakery"]


def test_empty_result():
    assert lines_from_parsed({"<OCR_WITH_REGION>": {"quad_boxes": [], "labels": []}}) == []

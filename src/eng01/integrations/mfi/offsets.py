"""Convert original-source code point spans to MFI's UTF-16 intervals."""


def to_utf16_span(source: str, start: int, end: int, matched_text: str) -> tuple[int, int]:
    if type(start) is not int or type(end) is not int or not 0 <= start < end <= len(source):
        raise ValueError("Invalid original-source interval")
    if source[start:end] != matched_text:
        raise ValueError("Evidence does not match original source")
    return (len(source[:start].encode("utf-16-le")) // 2,
            len(source[:end].encode("utf-16-le")) // 2)

SENTENCE_ENDINGS = (".", "!", "?", "…", "—", '"', "”", "’", "'", ")")


def clean_page_text(raw_text):
    lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
    if not lines:
        return ""

    longest = max(len(line) for line in lines)
    result = []
    current = ""

    for line in lines:
        current = f"{current} {line}".strip() if current else line
        wrapped = len(line) >= longest * 0.6 and not line.endswith(SENTENCE_ENDINGS)
        if not wrapped:
            result.append(current)
            current = ""

    if current:
        result.append(current)

    return "\n".join(result)
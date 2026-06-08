def escape_md(text: str) -> str:
    """Escape special characters for MarkdownV2."""
    special_chars = r"_*[]()~`>#+-=|{}.!"
    result = ""
    for char in text:
        if char in special_chars:
            result += "\\" + char
        else:
            result += char
    return result


SERVICE_NAMES = {
    "service_presentation": "\U0001f4ca Taqdimot yaratish",
    "service_video": "\U0001f3ac Video montaj",
    "service_deadline": "\U0001f4dd Dedlayn/Topshiriq",
}

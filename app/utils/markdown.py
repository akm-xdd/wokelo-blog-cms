# app/utils/markdown.py
def calculate_read_time(content_markdown: str) -> int:
    """Calculate reading time in minutes (200 wpm)"""
    word_count = len(content_markdown.split())
    return max(1, word_count // 200)
# app/utils/slug.py
import re
import unicodedata
from string import ascii_lowercase, digits
import random


def create_slug(text: str) -> str:
    """Convert text to URL-friendly slug"""
    # Normalize unicode characters
    text = unicodedata.normalize('NFKD', text)

    # Convert to lowercase
    text = text.lower()

    # Remove special characters, keep only alphanumeric and spaces
    text = re.sub(r'[^\w\s-]', '', text)

    # Replace spaces and multiple hyphens with single hyphen
    text = re.sub(r'[-\s]+', '-', text)

    # Strip leading/trailing hyphens
    text = text.strip('-')

    return text

def get_random_string(length: int = 6) -> str:
    chars = ascii_lowercase + digits
    return ''.join(random.choices(chars, k=length))
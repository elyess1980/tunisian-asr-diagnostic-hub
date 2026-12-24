"""Simple detection of phone numbers and e-mail addresses.

Limits: people's names and numbers written in words are NOT detected.
"""
import re

# 8 digits or more (length of a Tunisian number), possibly separated.
PHONE = re.compile(r"(?:\d[\s.\-()]{0,2}){7,}\d")
EMAIL = re.compile(r"[^\s@]+@[^\s@]+\.[^\s@]+")


def find_pii(text: str) -> str | None:
    if EMAIL.search(text):
        return "adresse e-mail"
    if PHONE.search(text):
        return "numero de 8 chiffres ou plus"
    return None

"""Shared, conservative normalization for Moroccan Arabic comments."""

import html
import re
import unicodedata


def clean_text(text):
    text = unicodedata.normalize("NFKC", html.unescape(text))
    text = re.sub(r"<[^>]*>", " ", text)
    text = re.sub(r"https?://\S+|www\.\S+", " ", text, flags=re.IGNORECASE)
    text = re.sub(r"[\u064b-\u065f\u0670\u0640]", "", text)
    text = text.translate(str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا"}))
    text = re.sub(r"(.)\1{3,}", r"\1\1\1", text)
    return " ".join(text.split())


def tokens(text):
    return re.findall(r"[^\W\d_]+|\d+", clean_text(text), flags=re.UNICODE)

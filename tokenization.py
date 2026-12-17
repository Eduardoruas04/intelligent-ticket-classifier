"""Tokenização importável para pipelines serializados com Joblib."""
from nltk.tokenize import wordpunct_tokenize


def tokenize(text: str) -> list[str]:
    # Evita serializar a expressão compilada e o sentinela de timeout do NLTK.
    return wordpunct_tokenize(text)

"""
NLP preprocessing service using NLTK (pure Python, no C++ required).
"""
import re
import nltk

# Download required NLTK data on first run
for resource in ["punkt_tab", "stopwords", "wordnet", "averaged_perceptron_tagger_eng"]:
    nltk.download(resource, quiet=True)

from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from nltk.tokenize import word_tokenize

from app.utils.logger import get_logger

logger = get_logger(__name__)

_lemmatizer = WordNetLemmatizer()
_stop_words = set(stopwords.words("english"))


def _clean_raw_text(text: str) -> str:
    text = text.lower()
    text = re.sub(r"http\S+|www\.\S+", " ", text)
    text = re.sub(r"\S+@\S+", " ", text)
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def preprocess(text: str) -> str:
    """
    Full NLP preprocessing pipeline:
    clean -> tokenise -> remove stop words -> lemmatise
    """
    cleaned = _clean_raw_text(text)
    tokens = word_tokenize(cleaned)
    result_tokens = [
        _lemmatizer.lemmatize(token)
        for token in tokens
        if token not in _stop_words and len(token) > 1
    ]
    result = " ".join(result_tokens)
    logger.debug("Preprocessing complete: %d tokens produced.", len(result_tokens))
    return result


def extract_keywords(text: str, top_n: int = 50) -> list[str]:
    """Extract meaningful keywords using POS tagging."""
    cleaned = _clean_raw_text(text)
    tokens = word_tokenize(cleaned)
    tagged = nltk.pos_tag(tokens)
    keywords = [
        _lemmatizer.lemmatize(word)
        for word, pos in tagged
        if pos.startswith(("NN", "VB")) and word not in _stop_words and len(word) > 2
    ]
    return sorted(set(keywords))[:top_n]
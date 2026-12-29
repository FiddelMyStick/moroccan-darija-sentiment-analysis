"""Reusable feature extraction for text, Word2Vec and Arabic BERT."""

from pathlib import Path

import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.pipeline import FeatureUnion

from .text import clean_text, tokens

ENCODER_NAME = "UBC-NLP/MARBERTv2"


def tfidf_features():
    return FeatureUnion([
        ("word", TfidfVectorizer(ngram_range=(1, 2), max_features=30000, sublinear_tf=True)),
        ("char", TfidfVectorizer(analyzer="char", ngram_range=(2, 5), max_features=50000, sublinear_tf=True)),
    ])


class Word2VecFeatures(BaseEstimator, TransformerMixin):
    def __init__(self, vector_size=100, epochs=20, seed=42):
        self.vector_size = vector_size
        self.epochs = epochs
        self.seed = seed

    def fit(self, texts, y=None):
        from gensim.models import Word2Vec

        sentences = [tokens(text) for text in texts]
        model = Word2Vec(sentences=sentences, vector_size=self.vector_size, window=5, min_count=2,
                         workers=1, seed=self.seed, epochs=self.epochs, sg=1)
        self.vectors_ = model.wv
        return self

    def transform(self, texts):
        result = []
        for text in texts:
            vectors = [self.vectors_[word] for word in tokens(text) if word in self.vectors_]
            result.append(np.mean(vectors, axis=0) if vectors else np.zeros(self.vector_size, dtype=np.float32))
        return np.asarray(result, dtype=np.float32)


class ArabicEncoder:
    def __init__(self, directory, device=None):
        import torch
        from transformers import AutoModel, AutoTokenizer

        self.torch = torch
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.tokenizer = AutoTokenizer.from_pretrained(str(directory), local_files_only=True)
        self.model = AutoModel.from_pretrained(str(directory), local_files_only=True).to(self.device).eval()

    def transform(self, texts, batch_size=16):
        chunks = []
        with self.torch.inference_mode():
            for start in range(0, len(texts), batch_size):
                batch = [clean_text(t) for t in texts[start:start + batch_size]]
                encoded = self.tokenizer(batch, padding=True, truncation=True, max_length=128,
                                         return_tensors="pt").to(self.device)
                hidden = self.model(**encoded).last_hidden_state
                mask = encoded["attention_mask"].unsqueeze(-1).to(hidden.dtype)
                pooled = (hidden * mask).sum(1) / mask.sum(1).clamp(min=1)
                chunks.append(pooled.cpu().numpy())
        return np.vstack(chunks) if chunks else np.empty((0, self.model.config.hidden_size), dtype=np.float32)


class FineTunedEncoder:
    """Return classifier logits from a saved fine-tuned MARBERT checkpoint."""

    def __init__(self, directory, device=None):
        import torch
        from transformers import AutoModelForSequenceClassification, AutoTokenizer

        self.torch = torch
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self.tokenizer = AutoTokenizer.from_pretrained(str(directory), local_files_only=True)
        self.model = AutoModelForSequenceClassification.from_pretrained(
            str(directory), local_files_only=True, use_kernels=False, attn_implementation="eager"
        ).to(self.device).eval()

    def transform(self, texts, batch_size=16):
        chunks = []
        with self.torch.inference_mode():
            for start in range(0, len(texts), batch_size):
                encoded = self.tokenizer([clean_text(t) for t in texts[start:start + batch_size]],
                                         padding=True, truncation=True, max_length=96, return_tensors="pt").to(self.device)
                chunks.append(self.model(**encoded).logits.cpu().numpy())
        return np.vstack(chunks) if chunks else np.empty((0, 2), dtype=np.float32)


class LogitClassifier:
    def predict(self, logits):
        return np.argmax(logits, axis=1)


def download_encoder(directory, model_name=ENCODER_NAME):
    from transformers import AutoModel, AutoTokenizer

    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModel.from_pretrained(model_name)
    tokenizer.save_pretrained(directory)
    model.save_pretrained(directory, safe_serialization=True)

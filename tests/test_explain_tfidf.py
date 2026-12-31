import unittest

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

from experiments.explain_tfidf import explain


class ExplainTests(unittest.TestCase):
    def test_score_decomposition(self):
        texts = ["زوين بزاف", "زوين مزيان", "خايب بزاف", "خايب ضعيف"]
        vectorizer = TfidfVectorizer(analyzer="char", ngram_range=(2, 3))
        features = vectorizer.fit_transform(texts)
        classifier = LogisticRegression().fit(features, [1, 1, 0, 0])
        result = explain(vectorizer, classifier, texts[0])
        self.assertAlmostEqual(result["decision_score"], result["intercept"] + result["sum_feature_contributions"])
        self.assertTrue(result["positive_features"])
        with self.assertRaises(ValueError):
            explain(vectorizer, classifier, texts[0], top=0)

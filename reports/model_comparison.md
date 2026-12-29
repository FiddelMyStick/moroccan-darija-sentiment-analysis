# Model comparison

Ranked by video-group validation macro F1.

| Model | Validation F1 | Hajar F1 | MSAC F1 |
|---|---:|---:|---:|
| marbert/logistic | 0.730 | 0.661 | 0.919 |
| marbert/svm | 0.726 | 0.651 | 0.898 |
| tfidf/svm | 0.701 | 0.625 | 0.843 |
| tfidf/logistic | 0.700 | 0.670 | 0.858 |
| marbert/random_forest | 0.685 | 0.654 | 0.852 |
| word2vec/logistic | 0.683 | 0.664 | 0.780 |
| word2vec/svm | 0.678 | 0.645 | 0.785 |
| tfidf/random_forest | 0.677 | 0.660 | 0.819 |
| word2vec/random_forest | 0.668 | 0.663 | 0.788 |

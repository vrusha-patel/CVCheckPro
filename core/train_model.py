import os
import joblib
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestRegressor
from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.base import BaseEstimator, TransformerMixin

# -----------------------------
# Custom Feature Extractor
# -----------------------------
class ResumeMetaFeatures(BaseEstimator, TransformerMixin):
    def fit(self, X, y=None):
        return self

    def transform(self, X):
        features = []
        for text in X:
            length = len(text.split())
            num_digits = sum(c.isdigit() for c in text)
            num_upper = sum(c.isupper() for c in text)

            features.append([
                length,
                num_digits,
                num_upper
            ])
        return np.array(features)


dataset_path = os.path.join(os.path.dirname(__file__), "resume_dataset.csv")
data = pd.read_csv(dataset_path)

# Drop any missing entries
data = data.dropna(subset=['text', 'score'])

X_texts = data['text'].astype(str).tolist()
y_scores = data['score'].tolist()

# Combined Feature Pipeline
pipeline = Pipeline([
    ('features', FeatureUnion([
        ('tfidf', TfidfVectorizer(
            stop_words='english',
            max_features=1000,
            ngram_range=(1, 2)
        )),
        ('meta', ResumeMetaFeatures())
    ])),
    ('model', RandomForestRegressor(
        n_estimators=200,
        max_depth=12,
        random_state=42
    ))
])

# Train Model
print("Training improved model...")
pipeline.fit(X_texts, y_scores)

# Save Model
model_path = os.path.join(os.getcwd(), "resume_scorer.joblib")
joblib.dump(pipeline, model_path)
print(f"Model saved at: {model_path}")

# Testing
test_resumes = [
    "Fresher python developer with HTML CSS",
    "Senior AI Engineer with 6 years experience, TensorFlow, AWS, deployed ML systems"
]

print("\n--- Predictions ---")
for text in test_resumes:
    score = pipeline.predict([text])[0]
    score = max(0, min(100, score))
    print(f"{score:.1f}% -> {text}")
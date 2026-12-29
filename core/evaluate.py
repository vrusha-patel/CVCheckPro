import os
import joblib
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestRegressor
from sklearn.pipeline import Pipeline, FeatureUnion
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score, mean_squared_error

# Custom Feature Extractor
class ResumeMetaFeatures(BaseEstimator, TransformerMixin):
    def fit(self, X, y=None):
        return self

    def transform(self, X):
        features = []
        for text in X:
            length = len(str(text).split())
            num_digits = sum(c.isdigit() for c in str(text))
            num_upper = sum(c.isupper() for c in str(text))

            features.append([
                length,
                num_digits,
                num_upper
            ])
        return np.array(features)

# Load data
dataset_path = os.path.join(os.path.dirname(__file__), "resume_dataset.csv")
data = pd.read_csv(dataset_path)
data = data.dropna(subset=['text', 'score'])

X_texts = data['text'].tolist()
y_scores = data['score'].tolist()

# Split
X_train, X_test, y_train, y_test = train_test_split(X_texts, y_scores, test_size=0.2, random_state=42)

# Pipeline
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
print("Training model...")
pipeline.fit(X_train, y_train)

# Evaluate
y_pred = pipeline.predict(X_test)
mae = mean_absolute_error(y_test, y_pred)
mse = mean_squared_error(y_test, y_pred)
r2 = r2_score(y_test, y_pred)

print(f"Test Set Size: {len(y_test)}")
print(f"Mean Absolute Error (MAE): {mae:.2f}")
print(f"Mean Squared Error (MSE): {mse:.2f}")
print(f"R-squared Score (R2): {r2:.4f}")

# Overwriting train_model.py with the fix so it correctly uses pandas
import re
with open(os.path.join(os.path.dirname(__file__), "train_model.py"), "r", encoding='utf-8') as f:
    content = f.read()

fixed_content = re.sub(
    r"data = \[\s*# IT Roles.*?\n\]\n\nX_texts = \[x\[0\] for x in data\]\n\ny_scores = \[x\[1\] for x in data\]", 
    "import pandas as pd\n\ndataset_path = os.path.join(os.path.dirname(__file__), 'resume_dataset.csv')\ndata = pd.read_csv(dataset_path)\ndata = data.dropna(subset=['text', 'score'])\n\nX_texts = data['text'].tolist()\ny_scores = data['score'].tolist()",
    content,
    flags=re.DOTALL
)

with open(os.path.join(os.path.dirname(__file__), "train_model.py"), "w", encoding='utf-8') as f:
    f.write(fixed_content)
    
print("Fixed train_model.py to correctly import pandas and read from CSV.")

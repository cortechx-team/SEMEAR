from sklearn.base import BaseEstimator, TransformerMixin
import pandas as pd
import numpy as np


class RareCategoryGrouper(BaseEstimator, TransformerMixin):
    def __init__(self, min_freq=1000, fill_value='OUTROS'):
        self.min_freq = min_freq
        self.fill_value = fill_value

    def fit(self, X, y=None):
        X_ = pd.Series(X.ravel())
        counts = X_.value_counts()
        self.frequent_cats_ = set(counts[counts >= self.min_freq].index)
        return self

    def transform(self, X):
        X_ = pd.Series(X.ravel())
        X_grouped = X_.where(X_.isin(self.frequent_cats_), other=self.fill_value)
        return X_grouped.to_numpy().reshape(-1, 1)

    def get_feature_names_out(self, input_features=None):
        if input_features is not None:
            return np.array([f"{input_features[0]}_grouped"], dtype=object)
        return np.array(['grouped'], dtype=object)
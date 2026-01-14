import numpy as np
import pandas as pd
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split


class DataFactory:
    def __init__(self):
        self.X = None
        self.y = None
        self.X_train = None
        self.X_test = None
        self.y_train = None
        self.y_test = None
        self.feature_names = ['长度', '宽度']
        self.target_names = ['毛毛虫', '甲壳虫']

    def generate_data(self, n_samples=200, noise_level=0.1, random_state=42):
        X, y = make_classification(
            n_samples=n_samples,
            n_features=2,
            n_informative=2,
            n_redundant=0,
            n_classes=2,
            n_clusters_per_class=1,
            class_sep=1.0 - noise_level,
            random_state=random_state
        )
        
        X = X * 10 + 5
        X = np.abs(X)
        
        self.X = X
        self.y = y
        
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            X, y, test_size=0.2, random_state=random_state
        )
        
        return self.X, self.y

    def get_dataframe(self):
        if self.X is None:
            return None
        
        df = pd.DataFrame(self.X, columns=self.feature_names)
        df['类别'] = [self.target_names[i] for i in self.y]
        return df

    def export_to_csv(self, filename='beetle_data.csv'):
        df = self.get_dataframe()
        if df is not None:
            df.to_csv(filename, index=False, encoding='utf-8-sig')
            return True
        return False

    def get_data_info(self):
        if self.X is None:
            return None
        
        info = {
            '总样本数': len(self.X),
            '训练集样本数': len(self.X_train),
            '测试集样本数': len(self.X_test),
            '甲壳虫数量': sum(self.y == 1),
            '毛毛虫数量': sum(self.y == 0),
            '特征范围': {
                '长度': (self.X[:, 0].min(), self.X[:, 0].max()),
                '宽度': (self.X[:, 1].min(), self.X[:, 1].max())
            }
        }
        return info

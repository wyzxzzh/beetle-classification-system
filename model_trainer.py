import time
import numpy as np
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, classification_report


class ModelTrainer:
    def __init__(self):
        self.model = None
        self.model_name = None
        self.model_params = {}
        self.training_time = 0
        self.metrics = {}
        self.predictions = None
        self.probabilities = None

    def create_model(self, model_type, params=None):
        if params is None:
            params = {}

        self.model_params = params

        if model_type == 'SVM':
            kernel = params.get('kernel', 'rbf')
            self.model = SVC(kernel=kernel, probability=True, random_state=42)
            self.model_name = 'SVM'
        elif model_type == 'Random Forest':
            n_estimators = params.get('n_estimators', 100)
            self.model = RandomForestClassifier(n_estimators=n_estimators, random_state=42)
            self.model_name = 'Random Forest'
        elif model_type == 'Logistic Regression':
            self.model = LogisticRegression(random_state=42, max_iter=1000)
            self.model_name = 'Logistic Regression'
        elif model_type == 'KNN':
            n_neighbors = params.get('n_neighbors', 5)
            self.model = KNeighborsClassifier(n_neighbors=n_neighbors)
            self.model_name = 'KNN'
        else:
            raise ValueError(f"不支持的模型类型: {model_type}")

        return self.model

    def train(self, X_train, y_train):
        start_time = time.time()
        self.model.fit(X_train, y_train)
        self.training_time = time.time() - start_time
        return self.training_time

    def evaluate(self, X_test, y_test):
        self.predictions = self.model.predict(X_test)
        self.probabilities = self.model.predict_proba(X_test)

        self.metrics = {
            '准确率': accuracy_score(y_test, self.predictions),
            '精确率': precision_score(y_test, self.predictions, average='binary'),
            '召回率': recall_score(y_test, self.predictions, average='binary')
        }

        return self.metrics

    def predict_single(self, X):
        if self.model is None:
            raise ValueError("模型未训练")
        
        prediction = self.model.predict([X])[0]
        probability = self.model.predict_proba([X])[0]
        
        return prediction, probability

    def get_model_info(self):
        if self.model is None:
            return None

        info = {
            '模型名称': self.model_name,
            '参数': self.model_params,
            '训练时间': f"{self.training_time:.4f}秒",
            '评估指标': self.metrics
        }
        return info

    def get_model_coefficients(self):
        if self.model_name == 'Logistic Regression':
            return {
                '系数': self.model.coef_[0],
                '截距': self.model.intercept_[0]
            }
        return None

    def get_feature_importance(self):
        if self.model_name in ['Random Forest', 'Logistic Regression']:
            if hasattr(self.model, 'feature_importances_'):
                return self.model.feature_importances_
            elif hasattr(self.model, 'coef_'):
                return np.abs(self.model.coef_[0])
        return None

    def get_tree_structure(self):
        if self.model_name == 'Random Forest':
            return self.model.estimators_[0]
        return None

    def generate_code(self):
        code_template = f"""
# 导入必要的库
from sklearn.{self._get_import_path()} import {self._get_class_name()}
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

# 准备数据
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# 创建模型
model = {self._get_class_name()}({self._get_params_string()})

# 训练模型
model.fit(X_train, y_train)

# 预测
y_pred = model.predict(X_test)

# 评估
accuracy = accuracy_score(y_test, y_pred)
print(f"准确率: {{accuracy:.4f}}")
"""
        return code_template

    def _get_import_path(self):
        if self.model_name == 'SVM':
            return 'svm'
        elif self.model_name == 'Random Forest':
            return 'ensemble'
        elif self.model_name == 'Logistic Regression':
            return 'linear_model'
        elif self.model_name == 'KNN':
            return 'neighbors'
        return ''

    def _get_class_name(self):
        if self.model_name == 'SVM':
            return 'SVC'
        elif self.model_name == 'Random Forest':
            return 'RandomForestClassifier'
        elif self.model_name == 'Logistic Regression':
            return 'LogisticRegression'
        elif self.model_name == 'KNN':
            return 'KNeighborsClassifier'
        return ''

    def _get_params_string(self):
        params = []
        for key, value in self.model_params.items():
            if isinstance(value, str):
                params.append(f"{key}='{value}'")
            else:
                params.append(f"{key}={value}")
        
        if self.model_name == 'SVM' and 'kernel' not in self.model_params:
            params.append("kernel='rbf'")
        if self.model_name == 'SVM':
            params.append("probability=True")
        if self.model_name == 'Random Forest' and 'n_estimators' not in self.model_params:
            params.append("n_estimators=100")
        if self.model_name == 'KNN' and 'n_neighbors' not in self.model_params:
            params.append("n_neighbors=5")
        
        if self.model_name not in ['KNN']:
            params.append("random_state=42")
        
        return ', '.join(params)

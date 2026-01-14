import numpy as np
from data_factory import DataFactory
from visualizer import Visualizer


class PredictionEngine:
    def __init__(self):
        self.visualizer = Visualizer()

    def predict(self, model, X, y, target_names, length, width):
        if model is None:
            raise ValueError("模型未训练")

        query_point = np.array([length, width]).reshape(1, -1)
        prediction = model.predict(query_point)[0]
        probability = model.predict_proba(query_point)[0]

        result = {
            'prediction': int(prediction),
            'predicted_class': target_names[prediction],
            'probability': probability,
            'confidence': float(probability[prediction]),
            'query_point': query_point.flatten(),
            'all_probabilities': {
                target_names[i]: float(probability[i]) for i in range(len(target_names))
            }
        }

        return result

    def batch_predict(self, model, X_test):
        if model is None:
            raise ValueError("模型未训练")

        predictions = model.predict(X_test)
        probabilities = model.predict_proba(X_test)

        return predictions, probabilities

    def get_prediction_explanation(self, result):
        predicted_class = result['predicted_class']
        confidence = result['confidence']
        length = result['query_point'][0]
        width = result['query_point'][1]

        explanation = f"""
## 预测结果

**输入数据:**
- 长度: {length:.2f}
- 宽度: {width:.2f}

**预测结果:**
- 类别: **{predicted_class}**
- 置信度: **{confidence*100:.2f}%**

**各类别概率:**
"""
        for class_name, prob in result['all_probabilities'].items():
            bar_length = int(prob * 50)
            explanation += f"- {class_name}: {prob*100:.2f}% {'█' * bar_length}\n"

        explanation += f"""
**预测说明:**
- 置信度 > 80%: 模型非常确定
- 置信度 60-80%: 模型比较确定
- 置信度 < 60%: 模型不太确定，建议检查数据或使用其他模型
"""

        return explanation

    def visualize_prediction(self, model, X, y, target_names, result):
        fig = self.visualizer.plot_prediction_result(
            X, y, target_names,
            result['query_point'],
            result['prediction'],
            result['probability']
        )
        return fig

    def visualize_knn_neighbors(self, model, X, y, target_names, query_point, k=5):
        fig = self.visualizer.plot_knn_neighbors(
            model, X, y, target_names, query_point, k
        )
        return fig

    def get_decision_explanation(self, model, model_name, query_point, feature_names):
        explanation = f"""
## 决策过程解释

**模型类型:** {model_name}

**输入特征:**
"""
        for i, feature_name in enumerate(feature_names):
            explanation += f"- {feature_name}: {query_point[i]:.2f}\n"

        if model_name == 'Logistic Regression':
            explanation += self._explain_logistic_regression(model, query_point, feature_names)
        elif model_name == 'Random Forest':
            explanation += self._explain_random_forest(model, query_point, feature_names)
        elif model_name == 'KNN':
            explanation += self._explain_knn(model, query_point)
        elif model_name == 'SVM':
            explanation += self._explain_svm(model, query_point, feature_names)

        return explanation

    def _explain_logistic_regression(self, model, query_point, feature_names):
        coef = model.model.coef_[0]
        intercept = model.model.intercept_[0]

        z = intercept + np.dot(coef, query_point)
        probability = 1 / (1 + np.exp(-z))

        explanation = f"""
**逻辑回归决策过程:**

1. 计算线性组合 (z值):
   z = {intercept:.4f} + {' + '.join([f'{coef[i]:.4f} × {query_point[i]:.2f}' for i in range(len(feature_names))])}
   z = {z:.4f}

2. 应用 Sigmoid 函数:
   P(甲壳虫) = 1 / (1 + e^(-z))
   P(甲壳虫) = 1 / (1 + e^(-{z:.4f}))
   P(甲壳虫) = {probability:.4f} = {probability*100:.2f}%

3. 决策规则:
   - 如果 P(甲壳虫) ≥ 0.5，预测为甲壳虫
   - 如果 P(甲壳虫) < 0.5，预测为毛毛虫

**特征贡献分析:**
"""
        for i, feature_name in enumerate(feature_names):
            contribution = coef[i] * query_point[i]
            explanation += f"- {feature_name}: {coef[i]:.4f} × {query_point[i]:.2f} = {contribution:.4f}\n"

        return explanation

    def _explain_random_forest(self, model, query_point, feature_names):
        explanation = f"""
**随机森林决策过程:**

随机森林通过集成多个决策树进行投票决策。

1. 每棵树独立预测类别
2. 统计所有树的投票结果
3. 选择得票最多的类别作为最终预测

**特征重要性:**
"""
        if hasattr(model.model, 'feature_importances_'):
            importances = model.model.feature_importances_
            for i, feature_name in enumerate(feature_names):
                explanation += f"- {feature_name}: {importances[i]:.4f}\n"

        explanation += f"""
**决策树数量:** {len(model.model.estimators_)}
**最大深度:** {max([tree.get_depth() for tree in model.model.estimators_])}
"""

        return explanation

    def _explain_knn(self, model, query_point):
        distances, indices = model.model.kneighbors([query_point])
        k = model.model.n_neighbors

        explanation = f"""
**K近邻算法决策过程:**

1. 计算查询点与所有训练样本的距离
2. 找出距离最近的 {k} 个邻居
3. 统计这 {k} 个邻居的类别分布
4. 选择出现次数最多的类别作为预测结果

**最近的 {k} 个邻居:**
"""
        for i, (dist, idx) in enumerate(zip(distances[0], indices[0])):
            explanation += f"  邻居 {i+1}: 距离 = {dist:.4f}, 索引 = {idx}\n"

        return explanation

    def _explain_svm(self, model, query_point, feature_names):
        explanation = f"""
**支持向量机决策过程:**

SVM通过找到最优超平面来分割不同类别。

**核函数:** {model.model.kernel}

"""
        if model.model.kernel == 'linear':
            coef = model.model.coef_[0]
            intercept = model.model.intercept_[0]
            decision_value = np.dot(coef, query_point) + intercept

            explanation += f"""
**线性SVM决策过程:**

1. 计算决策函数值:
   f(x) = {intercept:.4f} + {' + '.join([f'{coef[i]:.4f} × {query_point[i]:.2f}' for i in range(len(feature_names))])}
   f(x) = {decision_value:.4f}

2. 决策规则:
   - 如果 f(x) > 0，预测为甲壳虫
   - 如果 f(x) < 0，预测为毛毛虫

**决策边界方程:**
{intercept:.4f} + {' + '.join([f'{coef[i]:.4f} × {feature_names[i]}' for i in range(len(feature_names))])} = 0

**支持向量数量:** {len(model.model.support_vectors_)}
"""
        else:
            explanation += f"""
**非线性SVM决策过程:**

使用 {model.model.kernel} 核函数将数据映射到高维空间，在高维空间中寻找最优超平面。

**支持向量数量:** {len(model.model.support_vectors_)}
"""

        return explanation

    def get_prediction_statistics(self, predictions, y_true, target_names):
        from sklearn.metrics import confusion_matrix, classification_report

        cm = confusion_matrix(y_true, predictions)
        report = classification_report(y_true, predictions, target_names=target_names, output_dict=True)

        stats = {
            'confusion_matrix': cm.tolist(),
            'classification_report': report,
            'accuracy': report['accuracy'],
            'precision': report['weighted avg']['precision'],
            'recall': report['weighted avg']['recall'],
            'f1_score': report['weighted avg']['f1-score']
        }

        return stats

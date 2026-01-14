import numpy as np
import plotly.graph_objects as go
from sklearn.tree import export_text, plot_tree
import matplotlib.pyplot as plt
import matplotlib
import io
import base64

matplotlib.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
matplotlib.rcParams['axes.unicode_minus'] = False


class ModelAnatomy:
    def __init__(self):
        pass

    def analyze_model(self, model, model_name, feature_names, target_names):
        analysis = {
            'model_type': model_name,
            'feature_names': feature_names,
            'target_names': target_names
        }

        if model_name == 'Logistic Regression':
            analysis.update(self._analyze_logistic_regression(model, feature_names))
        elif model_name == 'Random Forest':
            analysis.update(self._analyze_random_forest(model, feature_names))
        elif model_name == 'KNN':
            analysis.update(self._analyze_knn(model))
        elif model_name == 'SVM':
            analysis.update(self._analyze_svm(model, feature_names))

        return analysis

    def _analyze_logistic_regression(self, model, feature_names):
        coef = model.coef_[0]
        intercept = model.intercept_[0]

        equation = f"决策边界方程:\n"
        equation += f"{intercept:.4f} + "
        equation += " + ".join([f"{coef[i]:.4f} × {feature_names[i]}" for i in range(len(feature_names))])
        equation += " = 0"

        return {
            'type': 'Logistic Regression',
            'coefficients': dict(zip(feature_names, coef)),
            'intercept': float(intercept),
            'equation': equation,
            'feature_importance': np.abs(coef).tolist()
        }

    def _analyze_random_forest(self, model, feature_names):
        feature_importance = model.feature_importances_
        n_trees = len(model.estimators_)
        max_depth = max([tree.get_depth() for tree in model.estimators_])

        tree_structure = export_text(model.estimators_[0], feature_names=feature_names)

        return {
            'type': 'Random Forest',
            'n_estimators': n_trees,
            'max_depth': max_depth,
            'feature_importance': dict(zip(feature_names, feature_importance)),
            'tree_structure': tree_structure,
            'first_tree': model.estimators_[0]
        }

    def _analyze_knn(self, model):
        return {
            'type': 'KNN',
            'n_neighbors': model.n_neighbors,
            'algorithm': model.algorithm,
            'metric': model.metric
        }

    def _analyze_svm(self, model, feature_names):
        info = {
            'type': 'SVM',
            'kernel': model.kernel,
            'C': model.C
        }

        if model.kernel == 'linear':
            coef = model.coef_[0]
            intercept = model.intercept_[0]
            info['coefficients'] = dict(zip(feature_names, coef))
            info['intercept'] = float(intercept)
            info['equation'] = f"决策边界: {intercept:.4f} + {' + '.join([f'{coef[i]:.4f} × {feature_names[i]}' for i in range(len(feature_names))])} = 0"

        if hasattr(model, 'support_vectors_'):
            info['n_support_vectors'] = len(model.support_vectors_)

        return info

    def plot_tree_structure(self, tree_model, feature_names, target_names):
        fig, ax = plt.subplots(figsize=(20, 10))
        plot_tree(
            tree_model,
            feature_names=feature_names,
            class_names=target_names,
            filled=True,
            rounded=True,
            ax=ax,
            fontsize=10
        )
        plt.tight_layout()

        buf = io.BytesIO()
        plt.savefig(buf, format='png', dpi=150, bbox_inches='tight')
        plt.close(fig)
        buf.seek(0)
        img_str = base64.b64encode(buf.read()).decode()

        return img_str

    def plot_coefficients(self, coefficients, feature_names):
        fig = go.Figure(go.Bar(
            x=list(coefficients.values()),
            y=list(coefficients.keys()),
            orientation='h',
            marker_color=['red' if x < 0 else 'blue' for x in coefficients.values()]
        ))

        fig.update_layout(
            title='回归系数',
            xaxis_title='系数值',
            yaxis_title='特征',
            template='plotly_white',
            width=600,
            height=400
        )

        return fig

    def plot_feature_importance(self, importance_dict):
        fig = go.Figure(go.Bar(
            x=list(importance_dict.values()),
            y=list(importance_dict.keys()),
            orientation='h',
            marker_color='lightblue'
        ))

        fig.update_layout(
            title='特征重要性',
            xaxis_title='重要性',
            yaxis_title='特征',
            template='plotly_white',
            width=600,
            height=400
        )

        return fig

    def generate_explanation_text(self, analysis):
        text = f"""
# 模型解剖分析

## 模型类型: {analysis['model_type']}

"""
        if analysis['type'] == 'Logistic Regression':
            text += f"""
### 逻辑回归原理

逻辑回归使用 Sigmoid 函数将线性组合映射到 [0, 1] 区间，表示属于正类的概率。

**决策边界方程:**
{analysis['equation']}

**回归系数:**
"""
            for feature, coef in analysis['coefficients'].items():
                text += f"- {feature}: {coef:.4f}\n"
            text += f"\n**截距:** {analysis['intercept']:.4f}\n"

            text += f"""
**系数解释:**
- 正系数表示该特征增加会提高预测为甲壳虫的概率
- 负系数表示该特征增加会降低预测为甲壳虫的概率
- 系数绝对值越大，该特征对预测结果的影响越大
"""

        elif analysis['type'] == 'Random Forest':
            text += f"""
### 随机森林原理

随机森林是多个决策树的集成，通过投票机制决定最终分类结果。

**模型参数:**
- 树的数量: {analysis['n_estimators']}
- 最大深度: {analysis['max_depth']}

**特征重要性:**
"""
            for feature, importance in sorted(analysis['feature_importance'].items(), key=lambda x: x[1], reverse=True):
                text += f"- {feature}: {importance:.4f}\n"

            text += f"""
**第一棵树的结构:**
```
{analysis['tree_structure'][:500]}...
```
*(仅显示前500字符，完整结构请查看可视化)*
"""

        elif analysis['type'] == 'KNN':
            text += f"""
### K近邻算法原理

KNN通过查找训练集中距离最近的K个样本，根据多数投票进行分类。

**模型参数:**
- K值 (n_neighbors): {analysis['n_neighbors']}
- 算法: {analysis['algorithm']}
- 距离度量: {analysis['metric']}

**算法特点:**
- 惰性学习：训练时只是存储数据，预测时才计算
- 无参数模型：没有显式的训练过程
- 对异常值敏感
"""

        elif analysis['type'] == 'SVM':
            text += f"""
### 支持向量机原理

SVM寻找最优超平面，最大化类别间的间隔。

**模型参数:**
- 核函数: {analysis['kernel']}
- 正则化参数 C: {analysis['C']}
"""
            if 'n_support_vectors' in analysis:
                text += f"- 支持向量数量: {analysis['n_support_vectors']}\n"

            if 'equation' in analysis:
                text += f"""
**决策边界方程:**
{analysis['equation']}
"""

            text += f"""
**核函数说明:**
- linear: 线性核，适用于线性可分数据
- rbf: 径向基函数核，可以处理非线性可分数据
- poly: 多项式核
"""

        return text

    def generate_code_snippet(self, model_name, params=None):
        if params is None:
            params = {}

        if model_name == 'SVM':
            code = f"""
# 支持向量机 (SVM)
from sklearn.svm import SVC

model = SVC(
    kernel='{params.get('kernel', 'rbf')}',
    C={params.get('C', 1.0)},
    probability=True,
    random_state=42
)

model.fit(X_train, y_train)
"""
        elif model_name == 'Random Forest':
            code = f"""
# 随机森林
from sklearn.ensemble import RandomForestClassifier

model = RandomForestClassifier(
    n_estimators={params.get('n_estimators', 100)},
    max_depth={params.get('max_depth', None)},
    random_state=42
)

model.fit(X_train, y_train)

# 查看特征重要性
importances = model.feature_importances_
for feature, importance in zip(feature_names, importances):
    print(f"{{feature}}: {{importance:.4f}}")
"""
        elif model_name == 'Logistic Regression':
            code = f"""
# 逻辑回归
from sklearn.linear_model import LogisticRegression

model = LogisticRegression(
    random_state=42,
    max_iter=1000
)

model.fit(X_train, y_train)

# 查看回归系数
coefficients = model.coef_[0]
intercept = model.intercept_[0]

print("决策边界方程:")
print(f"{{intercept:.4f}} + {{' + '.join([f'{{coefficients[i]:.4f}} × {{feature_names[i]}}' for i in range(len(feature_names))])}} = 0")
"""
        elif model_name == 'KNN':
            code = f"""
# K近邻算法
from sklearn.neighbors import KNeighborsClassifier

model = KNeighborsClassifier(
    n_neighbors={params.get('n_neighbors', 5)},
    algorithm='auto',
    metric='minkowski'
)

model.fit(X_train, y_train)

# 查找最近的邻居
distances, indices = model.kneighbors([[new_length, new_width]])
print(f"最近的 {model.n_neighbors} 个邻居:")
for i, (dist, idx) in enumerate(zip(distances[0], indices[0])):
    print(f"  邻居 {{i+1}}: 距离={{dist:.4f}}, 类别={{y_train[idx]}}")
"""
        else:
            code = "# 未知模型类型"

        return code

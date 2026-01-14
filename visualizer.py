import numpy as np
import matplotlib.pyplot as plt
import plotly.graph_objects as go
from plotly.subplots import make_subplots


class Visualizer:
    def __init__(self):
        self.colors = {
            '毛毛虫': '#FF6B6B',
            '甲壳虫': '#4ECDC4',
            '毛毛虫_边界': 'rgba(255, 107, 107, 0.3)',
            '甲壳虫_边界': 'rgba(78, 205, 196, 0.3)'
        }

    def plot_data_scatter(self, X, y, target_names):
        fig = go.Figure()

        for i, class_name in enumerate(target_names):
            mask = y == i
            fig.add_trace(go.Scatter(
                x=X[mask, 0],
                y=X[mask, 1],
                mode='markers',
                name=class_name,
                marker=dict(
                    size=10,
                    color=self.colors[class_name],
                    line=dict(width=1, color='white')
                )
            ))

        fig.update_layout(
            title='甲壳虫分类数据分布',
            xaxis_title='长度',
            yaxis_title='宽度',
            hovermode='closest',
            template='plotly_white',
            width=800,
            height=600
        )

        return fig

    def plot_decision_boundary(self, model, X, y, target_names, resolution=100):
        if model is None:
            return None

        x_min, x_max = X[:, 0].min() - 1, X[:, 0].max() + 1
        y_min, y_max = X[:, 1].min() - 1, X[:, 1].max() + 1

        xx, yy = np.meshgrid(
            np.linspace(x_min, x_max, resolution),
            np.linspace(y_min, y_max, resolution)
        )

        Z = model.predict(np.c_[xx.ravel(), yy.ravel()])
        Z = Z.reshape(xx.shape)

        fig = go.Figure()

        fig.add_trace(go.Contour(
            x=np.linspace(x_min, x_max, resolution),
            y=np.linspace(y_min, y_max, resolution),
            z=Z,
            colorscale=[[0, self.colors['毛毛虫_边界']], [1, self.colors['甲壳虫_边界']]],
            showscale=False,
            opacity=0.5,
            hoverinfo='skip'
        ))

        for i, class_name in enumerate(target_names):
            mask = y == i
            fig.add_trace(go.Scatter(
                x=X[mask, 0],
                y=X[mask, 1],
                mode='markers',
                name=class_name,
                marker=dict(
                    size=10,
                    color=self.colors[class_name],
                    line=dict(width=2, color='white')
                )
            ))

        fig.update_layout(
            title=f'{model.__class__.__name__} 决策边界',
            xaxis_title='长度',
            yaxis_title='宽度',
            hovermode='closest',
            template='plotly_white',
            width=800,
            height=600
        )

        return fig

    def plot_knn_neighbors(self, model, X, y, target_names, query_point, k=5):
        fig = go.Figure()

        for i, class_name in enumerate(target_names):
            mask = y == i
            fig.add_trace(go.Scatter(
                x=X[mask, 0],
                y=X[mask, 1],
                mode='markers',
                name=class_name,
                marker=dict(
                    size=8,
                    color=self.colors[class_name],
                    opacity=0.5
                )
            ))

        distances, indices = model.kneighbors([query_point])
        neighbors = X[indices[0]]

        fig.add_trace(go.Scatter(
            x=neighbors[:, 0],
            y=neighbors[:, 1],
            mode='markers',
            name=f'最近的{k}个邻居',
            marker=dict(
                size=12,
                color='gold',
                line=dict(width=2, color='orange')
            )
        ))

        for neighbor in neighbors:
            fig.add_trace(go.Scatter(
                x=[query_point[0], neighbor[0]],
                y=[query_point[1], neighbor[1]],
                mode='lines',
                showlegend=False,
                line=dict(color='orange', width=2, dash='dash')
            ))

        fig.add_trace(go.Scatter(
            x=[query_point[0]],
            y=[query_point[1]],
            mode='markers',
            name='预测点',
            marker=dict(
                size=20,
                color='red',
                symbol='star',
                line=dict(width=2, color='white')
            )
        ))

        fig.update_layout(
            title='KNN 邻居可视化',
            xaxis_title='长度',
            yaxis_title='宽度',
            hovermode='closest',
            template='plotly_white',
            width=800,
            height=600
        )

        return fig

    def plot_feature_importance(self, model, feature_names):
        if hasattr(model, 'feature_importances_'):
            importance = model.feature_importances_
        elif hasattr(model, 'coef_'):
            importance = np.abs(model.coef_[0])
        else:
            return None

        fig = go.Figure(go.Bar(
            x=feature_names,
            y=importance,
            marker_color='lightblue'
        ))

        fig.update_layout(
            title='特征重要性',
            xaxis_title='特征',
            yaxis_title='重要性',
            template='plotly_white',
            width=600,
            height=400
        )

        return fig

    def plot_model_comparison(self, metrics_dict):
        models = list(metrics_dict.keys())
        accuracies = [metrics_dict[m]['准确率'] for m in models]
        precisions = [metrics_dict[m]['精确率'] for m in models]
        recalls = [metrics_dict[m]['召回率'] for m in models]

        fig = go.Figure()

        fig.add_trace(go.Bar(name='准确率', x=models, y=accuracies))
        fig.add_trace(go.Bar(name='精确率', x=models, y=precisions))
        fig.add_trace(go.Bar(name='召回率', x=models, y=recalls))

        fig.update_layout(
            title='模型性能对比',
            xaxis_title='模型',
            yaxis_title='分数',
            barmode='group',
            template='plotly_white',
            width=800,
            height=500
        )

        return fig

    def plot_prediction_result(self, X, y, target_names, query_point, prediction, probability):
        fig = go.Figure()

        for i, class_name in enumerate(target_names):
            mask = y == i
            fig.add_trace(go.Scatter(
                x=X[mask, 0],
                y=X[mask, 1],
                mode='markers',
                name=class_name,
                marker=dict(
                    size=8,
                    color=self.colors[class_name],
                    opacity=0.5
                )
            ))

        predicted_class = target_names[prediction]
        fig.add_trace(go.Scatter(
            x=[query_point[0]],
            y=[query_point[1]],
            mode='markers',
            name=f'预测: {predicted_class} ({probability[prediction]*100:.1f}%)',
            marker=dict(
                size=25,
                color=self.colors[predicted_class],
                symbol='star',
                line=dict(width=3, color='white')
            )
        ))

        fig.update_layout(
            title=f'预测结果: {predicted_class} (置信度: {probability[prediction]*100:.1f}%)',
            xaxis_title='长度',
            yaxis_title='宽度',
            hovermode='closest',
            template='plotly_white',
            width=800,
            height=600
        )

        return fig

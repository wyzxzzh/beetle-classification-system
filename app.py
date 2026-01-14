import streamlit as st
import numpy as np
import pandas as pd
from data_factory import DataFactory
from model_trainer import ModelTrainer
from visualizer import Visualizer
from model_manager import ModelManager
from model_anatomy import ModelAnatomy
from prediction_engine import PredictionEngine


st.set_page_config(
    page_title="甲壳虫分类教学系统",
    page_icon="🐞",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("🐞 甲壳虫分类教学系统")
st.markdown("---")

if 'data_factory' not in st.session_state:
    st.session_state.data_factory = DataFactory()
if 'model_trainer' not in st.session_state:
    st.session_state.model_trainer = ModelTrainer()
if 'visualizer' not in st.session_state:
    st.session_state.visualizer = Visualizer()
if 'model_manager' not in st.session_state:
    st.session_state.model_manager = ModelManager()
if 'model_anatomy' not in st.session_state:
    st.session_state.model_anatomy = ModelAnatomy()
if 'prediction_engine' not in st.session_state:
    st.session_state.prediction_engine = PredictionEngine()

if 'data_generated' not in st.session_state:
    st.session_state.data_generated = False
if 'model_trained' not in st.session_state:
    st.session_state.model_trained = False


with st.sidebar:
    st.header("⚙️ 控制面板")

    st.subheader("📊 数据工厂")
    n_samples = st.slider("样本数量", 100, 1000, 200, 50)
    noise_level = st.slider("噪声水平", 0.0, 0.5, 0.1, 0.05)
    random_state = st.number_input("随机种子", 42, 100, 42, 1)

    col1, col2 = st.columns(2)
    with col1:
        if st.button("生成数据", use_container_width=True):
            with st.spinner("正在生成数据..."):
                st.session_state.data_factory.generate_data(n_samples, noise_level, random_state)
                st.session_state.data_generated = True
                st.session_state.model_trained = False
                st.success(f"成功生成 {n_samples} 个样本！")

    with col2:
        if st.button("导出CSV", use_container_width=True):
            if st.session_state.data_generated:
                if st.session_state.data_factory.export_to_csv():
                    st.success("数据已导出为 beetle_data.csv")
            else:
                st.warning("请先生成数据")

    st.markdown("---")

    st.subheader("🤖 模型训练")
    model_type = st.selectbox(
        "选择算法",
        ["SVM", "Random Forest", "Logistic Regression", "KNN"]
    )

    params = {}
    if model_type == "KNN":
        params['n_neighbors'] = st.slider("K值 (n_neighbors)", 1, 20, 5, 1)
    elif model_type == "Random Forest":
        params['n_estimators'] = st.slider("树的数量 (n_estimators)", 10, 200, 100, 10)
    elif model_type == "SVM":
        params['kernel'] = st.selectbox("核函数", ["rbf", "linear", "poly"])

    if st.button("训练模型", use_container_width=True):
        if not st.session_state.data_generated:
            st.error("请先生成数据！")
        else:
            with st.spinner("正在训练模型..."):
                st.session_state.model_trainer.create_model(model_type, params)
                training_time = st.session_state.model_trainer.train(
                    st.session_state.data_factory.X_train,
                    st.session_state.data_factory.y_train
                )
                metrics = st.session_state.model_trainer.evaluate(
                    st.session_state.data_factory.X_test,
                    st.session_state.data_factory.y_test
                )
                st.session_state.model_trained = True
                st.success(f"模型训练完成！用时: {training_time:.4f}秒")

    st.markdown("---")

    st.subheader("💾 模型仓库")
    col3, col4 = st.columns(2)
    with col3:
        if st.button("保存模型", use_container_width=True):
            if st.session_state.model_trained:
                filepath, metadata = st.session_state.model_manager.save_model(
                    st.session_state.model_trainer.model,
                    model_type,
                    st.session_state.model_trainer.metrics,
                    params
                )
                st.success(f"模型已保存！\n{filepath}")
            else:
                st.warning("请先训练模型")

    with col4:
        uploaded_file = st.file_uploader("加载模型", type=['joblib'], label_visibility="collapsed")

    if uploaded_file:
        try:
            import tempfile
            with tempfile.NamedTemporaryFile(delete=False, suffix='.joblib') as tmp:
                tmp.write(uploaded_file.read())
                tmp_path = tmp.name

            model, metadata = st.session_state.model_manager.load_model(tmp_path)
            st.session_state.model_trainer.model = model
            st.session_state.model_trainer.model_name = metadata.get('model_name', 'Unknown')
            st.session_state.model_trainer.metrics = metadata.get('metrics', {})
            st.session_state.model_trained = True
            st.success(f"模型加载成功！\n{metadata.get('model_name', 'Unknown')}")
        except Exception as e:
            st.error(f"加载模型失败: {str(e)}")

    st.markdown("---")

    st.subheader("📋 已保存的模型")
    saved_models = st.session_state.model_manager.list_models()
    if saved_models:
        for model_info in saved_models[:5]:
            with st.expander(f"📦 {model_info['model_name']} - {model_info.get('saved_at', 'Unknown')}"):
                st.write(f"**文件:** {model_info['filename']}")
                st.write(f"**准确率:** {model_info.get('metrics', {}).get('准确率', 0):.4f}")
                if st.button(f"删除 {model_info['filename']}", key=f"del_{model_info['filename']}"):
                    if st.session_state.model_manager.delete_model(model_info['filepath']):
                        st.success("模型已删除")
                        st.rerun()


tab1, tab2, tab3, tab4 = st.tabs(["📊 数据分布", "🎯 决策边界", "🔬 模型解剖", "🎮 预测游乐场"])


with tab1:
    st.header("数据分布可视化")

    if st.session_state.data_generated:
        col1, col2 = st.columns([2, 1])

        with col1:
            fig = st.session_state.visualizer.plot_data_scatter(
                st.session_state.data_factory.X,
                st.session_state.data_factory.y,
                st.session_state.data_factory.target_names
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.subheader("📈 数据信息")
            info = st.session_state.data_factory.get_data_info()
            if info:
                for key, value in info.items():
                    if key == '特征范围':
                        st.write(f"**{key}:**")
                        for feature, (min_val, max_val) in value.items():
                            st.write(f"  - {feature}: [{min_val:.2f}, {max_val:.2f}]")
                    else:
                        st.write(f"**{key}:** {value}")

        st.subheader("📋 数据预览")
        df = st.session_state.data_factory.get_dataframe()
        st.dataframe(df.head(20), use_container_width=True)
    else:
        st.info("👈 请在左侧面板生成数据")


with tab2:
    st.header("决策边界可视化")

    if st.session_state.model_trained:
        col1, col2 = st.columns([2, 1])

        with col1:
            fig = st.session_state.visualizer.plot_decision_boundary(
                st.session_state.model_trainer.model,
                st.session_state.data_factory.X,
                st.session_state.data_factory.y,
                st.session_state.data_factory.target_names
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.subheader("📊 模型性能")
            metrics = st.session_state.model_trainer.metrics
            if metrics:
                for metric_name, value in metrics.items():
                    st.metric(metric_name, f"{value:.4f}")

            st.subheader("⏱️ 训练信息")
            st.write(f"**训练时间:** {st.session_state.model_trainer.training_time:.4f}秒")
            st.write(f"**模型类型:** {st.session_state.model_trainer.model_name}")

            if st.session_state.model_trainer.model_name in ['Random Forest', 'Logistic Regression']:
                st.subheader("📊 特征重要性")
                importance = st.session_state.model_trainer.get_feature_importance()
                if importance is not None:
                    for feature, imp in zip(st.session_state.data_factory.feature_names, importance):
                        st.write(f"**{feature}:** {imp:.4f}")
    else:
        st.info("👈 请先在左侧面板生成数据并训练模型")


with tab3:
    st.header("模型解剖分析")

    if st.session_state.model_trained:
        col1, col2 = st.columns([1, 1])

        with col1:
            st.subheader("📝 模型分析")
            analysis = st.session_state.model_anatomy.analyze_model(
                st.session_state.model_trainer.model,
                st.session_state.model_trainer.model_name,
                st.session_state.data_factory.feature_names,
                st.session_state.data_factory.target_names
            )

            explanation = st.session_state.model_anatomy.generate_explanation_text(analysis)
            st.markdown(explanation)

            if st.session_state.model_trainer.model_name == 'Logistic Regression':
                st.subheader("📊 回归系数")
                coef_fig = st.session_state.model_anatomy.plot_coefficients(
                    analysis['coefficients'],
                    st.session_state.data_factory.feature_names
                )
                st.plotly_chart(coef_fig, use_container_width=True)

            elif st.session_state.model_trainer.model_name == 'Random Forest':
                st.subheader("📊 特征重要性")
                importance_fig = st.session_state.model_anatomy.plot_feature_importance(
                    analysis['feature_importance']
                )
                st.plotly_chart(importance_fig, use_container_width=True)

        with col2:
            st.subheader("💻 代码示例")
            code = st.session_state.model_anatomy.generate_code_snippet(
                st.session_state.model_trainer.model_name,
                st.session_state.model_trainer.model_params
            )
            st.code(code, language='python')

            if st.session_state.model_trainer.model_name == 'Random Forest':
                st.subheader("🌳 决策树结构")
                if st.button("显示第一棵树"):
                    tree_img = st.session_state.model_anatomy.plot_tree_structure(
                        analysis['first_tree'],
                        st.session_state.data_factory.feature_names,
                        st.session_state.data_factory.target_names
                    )
                    st.image(f"data:image/png;base64,{tree_img}")
    else:
        st.info("👈 请先在左侧面板生成数据并训练模型")


with tab4:
    st.header("预测游乐场")

    if st.session_state.model_trained:
        col1, col2 = st.columns([2, 1])

        with col1:
            st.subheader("🎯 交互式预测")

            length = st.slider("长度", 0.0, 20.0, 10.0, 0.1)
            width = st.slider("宽度", 0.0, 20.0, 10.0, 0.1)

            if st.button("预测", use_container_width=True):
                with st.spinner("正在预测..."):
                    result = st.session_state.prediction_engine.predict(
                        st.session_state.model_trainer.model,
                        st.session_state.data_factory.X,
                        st.session_state.data_factory.y,
                        st.session_state.data_factory.target_names,
                        length,
                        width
                    )

                    st.success(f"预测结果: **{result['predicted_class']}**")
                    st.info(f"置信度: **{result['confidence']*100:.2f}%**")

                    col1a, col1b = st.columns(2)
                    with col1a:
                        st.metric("甲壳虫概率", f"{result['all_probabilities']['甲壳虫']*100:.2f}%")
                    with col1b:
                        st.metric("毛毛虫概率", f"{result['all_probabilities']['毛毛虫']*100:.2f}%")

                    fig = st.session_state.prediction_engine.visualize_prediction(
                        st.session_state.model_trainer.model,
                        st.session_state.data_factory.X,
                        st.session_state.data_factory.y,
                        st.session_state.data_factory.target_names,
                        result
                    )
                    st.plotly_chart(fig, use_container_width=True)

                    if st.session_state.model_trainer.model_name == 'KNN':
                        st.subheader("🔍 KNN 邻居可视化")
                        knn_fig = st.session_state.prediction_engine.visualize_knn_neighbors(
                            st.session_state.model_trainer.model,
                            st.session_state.data_factory.X,
                            st.session_state.data_factory.y,
                            st.session_state.data_factory.target_names,
                            result['query_point'],
                            st.session_state.model_trainer.model_params.get('n_neighbors', 5)
                        )
                        st.plotly_chart(knn_fig, use_container_width=True)

        with col2:
            if 'result' in locals():
                st.subheader("📖 决策解释")
                explanation = st.session_state.prediction_engine.get_prediction_explanation(result)
                st.markdown(explanation)

                st.subheader("🧠 决策过程")
                decision_explanation = st.session_state.prediction_engine.get_decision_explanation(
                    st.session_state.model_trainer,
                    st.session_state.model_trainer.model_name,
                    result['query_point'],
                    st.session_state.data_factory.feature_names
                )
                st.markdown(decision_explanation)
            else:
                st.info("👈 请先点击预测按钮")
    else:
        st.info("👈 请先在左侧面板生成数据并训练模型")


st.markdown("---")
st.markdown("### 💡 使用提示")
st.markdown("""
1. **数据工厂**: 调整样本数量和噪声水平，生成不同的数据集
2. **模型训练**: 选择不同的算法和参数，观察模型性能变化
3. **决策边界**: 直观地看到模型如何"切割"数据空间
4. **模型解剖**: 深入理解模型的内部工作原理
5. **预测游乐场**: 输入新的数据进行预测，观察模型决策过程
""")

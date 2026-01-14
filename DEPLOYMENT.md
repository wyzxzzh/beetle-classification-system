# 部署指南

## 🚀 快速部署到 Streamlit Cloud（推荐）

### 步骤 1: 准备代码

确保项目包含以下文件：
- ✅ `app.py` - 主应用文件
- ✅ `requirements.txt` - 依赖列表
- ✅ `.streamlit/config.toml` - Streamlit 配置

### 步骤 2: 创建 GitHub 仓库

1. 访问 https://github.com/new
2. 创建新仓库（例如：`beetle-classification-system`）
3. 不要初始化 README（如果已有代码）

### 步骤 3: 推送代码到 GitHub

在项目目录中执行：

```bash
# 初始化 Git
git init

# 添加所有文件
git add .

# 提交
git commit -m "Initial commit: 甲壳虫分类教学系统"

# 重命名主分支为 main
git branch -M main

# 添加远程仓库（替换为你的仓库地址）
git remote add origin https://github.com/你的用户名/beetle-classification-system.git

# 推送到 GitHub
git push -u origin main
```

### 步骤 4: 部署到 Streamlit Cloud

1. 访问 https://share.streamlit.io
2. 点击 "Sign in" 使用 GitHub 账号登录
3. 点击 "New app" 按钮
4. 填写信息：
   - **Repository**: 选择你的仓库
   - **Branch**: `main`
   - **Main file path**: `app.py`
5. 点击 "Deploy" 按钮

### 步骤 5: 等待部署

- 部署通常需要 1-3 分钟
- 完成后会显示应用 URL，例如：`https://beetle-classification-system.streamlit.app`

---

## 🌐 其他部署方式

### Heroku 部署

1. 安装 Heroku CLI: https://devcenter.heroku.com/articles/heroku-cli

2. 创建 `Procfile`:
   ```
   web: streamlit run app.py --server.port=$PORT
   ```

3. 创建 `runtime.txt`:
   ```
   python-3.10
   ```

4. 部署:
   ```bash
   heroku login
   heroku create beetle-classification
   git push heroku main
   heroku open
   ```

### Docker 部署

1. 创建 `Dockerfile`:
   ```dockerfile
   FROM python:3.10-slim

   WORKDIR /app

   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt

   COPY . .

   EXPOSE 8501

   CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0"]
   ```

2. 构建并运行:
   ```bash
   docker build -t beetle-app .
   docker run -p 8501:8501 beetle-app
   ```

---

## 🔧 部署前检查清单

### 必需文件
- [ ] `app.py` - 主应用文件
- [ ] `requirements.txt` - Python 依赖
- [ ] `.streamlit/config.toml` - Streamlit 配置

### 配置检查
- [ ] 端口配置正确（Streamlit Cloud 自动处理）
- [ ] 文件路径使用相对路径
- [ ] 不依赖本地文件（如本地数据文件）

### 性能优化
- [ ] 添加缓存机制（`@st.cache_data`）
- [ ] 优化数据加载
- [ ] 减少不必要的重渲染

---

## 📊 Streamlit Cloud 限制

### 免费版限制
- **内存**: 1 GB
- **CPU**: 共享
- **运行时间**: 每次会话最多 24 小时
- **并发用户**: 有限制
- **带宽**: 每月 100 GB

### 付费版
- **专业版**: $20/月
  - 更高的内存和 CPU
  - 更长的运行时间
  - 优先支持

---

## 🛡️ 安全建议

1. **环境变量**: 使用 `st.secrets` 管理敏感信息
2. **访问控制**: Streamlit Cloud 支持密码保护
3. **HTTPS**: Streamlit Cloud 自动提供 HTTPS
4. **数据验证**: 验证用户输入

---

## 📈 监控和维护

### 查看日志
- Streamlit Cloud: 在应用页面点击 "Logs"
- 其他平台: 使用平台提供的日志工具

### 更新应用
```bash
# 修改代码后
git add .
git commit -m "Update"
git push
```

### 回滚
```bash
git revert HEAD
git push
```

---

## ❓ 常见问题

### Q: 部署失败怎么办？
A: 检查 `requirements.txt` 是否完整，查看部署日志

### Q: 如何自定义域名？
A: Streamlit Cloud 支持自定义域名，需要在设置中配置

### Q: 应用运行缓慢？
A: 优化代码，添加缓存，考虑升级到付费版

### Q: 如何保护应用？
A: 使用 Streamlit Cloud 的密码保护功能

---

## 📞 获取帮助

- Streamlit 文档: https://docs.streamlit.io
- Streamlit Community: https://discuss.streamlit.io
- GitHub Issues: https://github.com/streamlit/streamlit/issues

---

## 🎉 部署成功后

分享你的应用：
- 复制应用 URL
- 分享给同事、学生或朋友
- 在社交媒体上展示

祝部署顺利！🚀

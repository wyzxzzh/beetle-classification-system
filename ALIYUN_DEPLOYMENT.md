# 阿里云服务器部署指南

## 📋 目录
1. [服务器准备](#服务器准备)
2. [环境搭建](#环境搭建)
3. [代码上传](#代码上传)
4. [应用运行](#应用运行)
5. [反向代理配置](#反向代理配置)
6. [域名配置](#域名配置)
7. [安全设置](#安全设置)
8. [进程管理](#进程管理)
9. [常见问题](#常见问题)

---

## 🖥️ 服务器准备

### 1. 购买阿里云服务器

**推荐配置：**
- **CPU**: 2核
- **内存**: 4GB
- **带宽**: 3Mbps 或更高
- **操作系统**: Ubuntu 20.04 LTS 或 22.04 LTS
- **存储**: 40GB SSD

**购买步骤：**
1. 访问 https://www.aliyun.com/product/ecs
2. 点击"立即购买"
3. 选择配置（推荐 2核4GB）
4. 选择操作系统（Ubuntu 20.04）
5. 设置密码或使用密钥对
6. 完成购买

### 2. 连接服务器

**使用 SSH 连接：**
```bash
# 替换为你的服务器 IP 和用户名
ssh root@你的服务器IP

# 例如：
ssh root@47.96.123.456
```

**使用 Xshell 或 PuTTY（Windows 用户）：**
- 下载 Xshell: https://www.xshell.com/zh/xshell/
- 下载 PuTTY: https://www.putty.org/

---

## 🛠️ 环境搭建

### 1. 更新系统

```bash
# 更新软件包列表
sudo apt update

# 升级已安装的软件包
sudo apt upgrade -y
```

### 2. 安装 Python 3

```bash
# 安装 Python 3 和 pip
sudo apt install python3 python3-pip python3-venv -y

# 验证安装
python3 --version
pip3 --version
```

### 3. 安装 Git

```bash
sudo apt install git -y

# 验证安装
git --version
```

### 4. 创建项目目录

```bash
# 创建项目目录
sudo mkdir -p /var/www/beetle-app

# 设置权限
sudo chown -R $USER:$USER /var/www/beetle-app

# 进入项目目录
cd /var/www/beetle-app
```

### 5. 创建虚拟环境

```bash
# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate

# 看到提示符前面有 (venv) 表示激活成功
```

### 6. 安装依赖

```bash
# 升级 pip
pip install --upgrade pip

# 安装依赖
pip install -r requirements.txt
```

---

## 📤 代码上传

### 方法一：使用 Git（推荐）

```bash
# 如果代码在 GitHub
git clone https://github.com/你的用户名/beetle-classification-system.git .

# 或者从本地推送
git init
git add .
git commit -m "Deploy to Aliyun"
git remote add aliyun root@你的服务器IP:/var/www/beetle-app
git push aliyun main
```

### 方法二：使用 SCP（从本地上传）

在本地 Windows 命令行中：

```bash
# 上传所有文件
scp -r ./* root@你的服务器IP:/var/www/beetle-app/

# 或者使用 WinSCP 图形界面工具
# 下载地址: https://winscp.net/
```

### 方法三：使用 SFTP 工具

推荐工具：
- **WinSCP**: https://winscp.net/（Windows）
- **FileZilla**: https://filezilla-project.org/（跨平台）

---

## 🚀 应用运行

### 1. 配置 Streamlit

创建 `.streamlit/config.toml`：

```bash
mkdir -p .streamlit
nano .streamlit/config.toml
```

添加以下内容：

```toml
[server]
port = 8501
address = "0.0.0.0"
enableCORS = false
enableXsrfProtection = false
headless = true

[browser]
gatherUsageStats = false

[theme]
primaryColor = "#FF6B6B"
backgroundColor = "#FFFFFF"
secondaryBackgroundColor = "#F0F2F6"
textColor = "#262730"
font = "sans serif"
```

保存并退出（Ctrl+X, Y, Enter）

### 2. 测试运行

```bash
# 确保虚拟环境已激活
source venv/bin/activate

# 运行应用
streamlit run app.py
```

访问 `http://你的服务器IP:8501` 查看是否正常运行。

按 `Ctrl+C` 停止应用。

---

## 🌐 反向代理配置

### 1. 安装 Nginx

```bash
sudo apt install nginx -y

# 启动 Nginx
sudo systemctl start nginx

# 设置开机自启
sudo systemctl enable nginx
```

### 2. 配置 Nginx

创建配置文件：

```bash
sudo nano /etc/nginx/sites-available/beetle-app
```

添加以下内容：

```nginx
server {
    listen 80;
    server_name 你的域名.com www.你的域名.com;

    location / {
        proxy_pass http://127.0.0.1:8501;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # WebSocket 支持
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        
        # 超时设置
        proxy_connect_timeout 600;
        proxy_send_timeout 600;
        proxy_read_timeout 600;
        send_timeout 600;
    }
}
```

### 3. 启用配置

```bash
# 创建软链接
sudo ln -s /etc/nginx/sites-available/beetle-app /etc/nginx/sites-enabled/

# 测试配置
sudo nginx -t

# 重启 Nginx
sudo systemctl restart nginx
```

---

## 🔗 域名配置

### 1. 购买域名

在阿里云购买域名：https://wanwang.aliyun.com/

### 2. 解析域名

1. 登录阿里云控制台
2. 进入"域名" → "域名解析"
3. 添加解析记录：
   - **记录类型**: A
   - **主机记录**: @（或 www）
   - **记录值**: 你的服务器 IP
   - **TTL**: 600

### 3. 验证解析

```bash
# 在本地电脑运行
ping 你的域名.com
```

---

## 🔒 安全设置

### 1. 配置防火墙

```bash
# 启用 UFW
sudo ufw enable

# 允许 SSH
sudo ufw allow 22

# 允许 HTTP
sudo ufw allow 80

# 允许 HTTPS
sudo ufw allow 443

# 查看状态
sudo ufw status
```

### 2. 配置阿里云安全组

1. 登录阿里云控制台
2. 进入"云服务器 ECS" → "安全组"
3. 配置入方向规则：
   - **端口 22**: SSH（限制来源 IP）
   - **端口 80**: HTTP
   - **端口 443**: HTTPS

### 3. 安装 SSL 证书（HTTPS）

```bash
# 安装 Certbot
sudo apt install certbot python3-certbot-nginx -y

# 获取证书
sudo certbot --nginx -d 你的域名.com -d www.你的域名.com

# 自动续期
sudo certbot renew --dry-run
```

---

## 📊 进程管理

### 方法一：使用 Systemd（推荐）

创建服务文件：

```bash
sudo nano /etc/systemd/system/beetle-app.service
```

添加以下内容：

```ini
[Unit]
Description=Beetle Classification App
After=network.target

[Service]
User=root
WorkingDirectory=/var/www/beetle-app
Environment="PATH=/var/www/beetle-app/venv/bin"
ExecStart=/var/www/beetle-app/venv/bin/streamlit run app.py --server.port=8501
Restart=always

[Install]
WantedBy=multi-user.target
```

启动服务：

```bash
# 重新加载 systemd
sudo systemctl daemon-reload

# 启动服务
sudo systemctl start beetle-app

# 设置开机自启
sudo systemctl enable beetle-app

# 查看状态
sudo systemctl status beetle-app

# 查看日志
sudo journalctl -u beetle-app -f
```

### 方法二：使用 Supervisor

```bash
# 安装 Supervisor
sudo apt install supervisor -y

# 创建配置文件
sudo nano /etc/supervisor/conf.d/beetle-app.conf
```

添加以下内容：

```ini
[program:beetle-app]
directory=/var/www/beetle-app
command=/var/www/beetle-app/venv/bin/streamlit run app.py --server.port=8501
user=root
autostart=true
autorestart=true
stderr_logfile=/var/log/beetle-app.err.log
stdout_logfile=/var/log/beetle-app.out.log
```

启动：

```bash
# 重新加载配置
sudo supervisorctl reread
sudo supervisorctl update

# 启动应用
sudo supervisorctl start beetle-app

# 查看状态
sudo supervisorctl status
```

---

## 🔍 常见问题

### Q1: 应用无法访问

**检查步骤：**
```bash
# 检查服务状态
sudo systemctl status beetle-app

# 检查端口监听
sudo netstat -tlnp | grep 8501

# 检查 Nginx 日志
sudo tail -f /var/log/nginx/error.log
```

### Q2: 依赖安装失败

**解决方案：**
```bash
# 升级 pip
pip install --upgrade pip

# 使用国内镜像源
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### Q3: 内存不足

**解决方案：**
```bash
# 创建交换空间
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile

# 永久生效
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
```

### Q4: 如何更新应用

```bash
# 拉取最新代码
cd /var/www/beetle-app
git pull

# 重启服务
sudo systemctl restart beetle-app
```

### Q5: 如何备份数据

```bash
# 备份模型文件
tar -czf models_backup_$(date +%Y%m%d).tar.gz models/

# 备份到本地
scp root@服务器IP:/var/www/beetle-app/models_backup_*.tar.gz ./
```

---

## 📈 性能优化

### 1. 启用缓存

在 `app.py` 中添加缓存装饰器：

```python
@st.cache_data
def load_data():
    # 数据加载逻辑
    pass
```

### 2. 优化 Nginx

在 Nginx 配置中添加：

```nginx
# 启用 gzip 压缩
gzip on;
gzip_vary on;
gzip_min_length 1024;
gzip_types text/plain text/css text/xml text/javascript application/x-javascript application/xml+rss application/json;
```

### 3. 使用 CDN

将静态资源（图片、CSS、JS）上传到阿里云 OSS 或 CDN。

---

## 📞 获取帮助

- **阿里云文档**: https://help.aliyun.com/
- **Streamlit 文档**: https://docs.streamlit.io/
- **Nginx 文档**: https://nginx.org/en/docs/

---

## 🎉 部署完成

部署完成后，您可以通过以下方式访问应用：

- **HTTP**: http://你的域名.com
- **HTTPS**: https://你的域名.com（配置 SSL 后）

祝部署顺利！🚀

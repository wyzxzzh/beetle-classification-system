# 阿里云部署快速参考

## 🚀 快速部署（5分钟）

### 前提条件
- 已购买阿里云服务器（Ubuntu 20.04+）
- 已通过 SSH 连接到服务器

### 一键部署

```bash
# 1. 上传部署脚本到服务器
scp deploy_aliyun.sh root@你的服务器IP:/root/

# 2. 连接到服务器
ssh root@你的服务器IP

# 3. 运行部署脚本
chmod +x deploy_aliyun.sh
bash deploy_aliyun.sh

# 4. 上传代码
# 方法A: 使用 SCP
scp -r ./* root@你的服务器IP:/var/www/beetle-app/

# 方法B: 使用 Git
cd /var/www/beetle-app
git clone https://github.com/你的用户名/beetle-classification-system.git .

# 5. 重启服务
sudo systemctl restart beetle-app

# 6. 访问应用
# 在浏览器打开: http://你的服务器IP
```

---

## 📋 手动部署步骤

### 1. 环境搭建
```bash
# 更新系统
sudo apt update && sudo apt upgrade -y

# 安装 Python
sudo apt install python3 python3-pip python3-venv git -y

# 创建项目目录
sudo mkdir -p /var/www/beetle-app
cd /var/www/beetle-app

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置 Streamlit
```bash
mkdir -p .streamlit
nano .streamlit/config.toml
```

```toml
[server]
port = 8501
address = "0.0.0.0"
headless = true
```

### 3. 安装 Nginx
```bash
sudo apt install nginx -y
sudo systemctl start nginx
sudo systemctl enable nginx
```

### 4. 配置 Nginx
```bash
sudo nano /etc/nginx/sites-available/beetle-app
```

```nginx
server {
    listen 80;
    server_name _;

    location / {
        proxy_pass http://127.0.0.1:8501;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

```bash
sudo ln -s /etc/nginx/sites-available/beetle-app /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### 5. 配置 Systemd 服务
```bash
sudo nano /etc/systemd/system/beetle-app.service
```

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

```bash
sudo systemctl daemon-reload
sudo systemctl start beetle-app
sudo systemctl enable beetle-app
```

---

## 🔧 常用命令

### 服务管理
```bash
# 启动服务
sudo systemctl start beetle-app

# 停止服务
sudo systemctl stop beetle-app

# 重启服务
sudo systemctl restart beetle-app

# 查看状态
sudo systemctl status beetle-app

# 查看日志
sudo journalctl -u beetle-app -f
```

### 代码更新
```bash
cd /var/www/beetle-app

# Git 拉取
git pull

# 重启服务
sudo systemctl restart beetle-app
```

### Nginx 管理
```bash
# 测试配置
sudo nginx -t

# 重启 Nginx
sudo systemctl restart nginx

# 查看 Nginx 日志
sudo tail -f /var/log/nginx/error.log
```

---

## 🔒 安全配置

### 配置防火墙
```bash
sudo ufw enable
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw status
```

### 配置 SSL（HTTPS）
```bash
# 安装 Certbot
sudo apt install certbot python3-certbot-nginx -y

# 获取证书
sudo certbot --nginx -d 你的域名.com -d www.你的域名.com

# 自动续期
sudo certbot renew --dry-run
```

---

## 📊 监控和维护

### 查看系统资源
```bash
# CPU 和内存
htop

# 磁盘使用
df -h

# 网络连接
netstat -tlnp
```

### 日志查看
```bash
# 应用日志
sudo journalctl -u beetle-app -n 100

# Nginx 访问日志
sudo tail -f /var/log/nginx/access.log

# Nginx 错误日志
sudo tail -f /var/log/nginx/error.log
```

---

## 🆘 故障排查

### 应用无法访问
```bash
# 1. 检查服务状态
sudo systemctl status beetle-app

# 2. 检查端口监听
sudo netstat -tlnp | grep 8501

# 3. 检查 Nginx 配置
sudo nginx -t

# 4. 查看日志
sudo journalctl -u beetle-app -f
```

### 依赖安装失败
```bash
# 使用国内镜像源
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 内存不足
```bash
# 创建交换空间
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

---

## 📞 获取帮助

- **详细文档**: [ALIYUN_DEPLOYMENT.md](file:///d:\maomaoc/ALIYUN_DEPLOYMENT.md)
- **阿里云文档**: https://help.aliyun.com/
- **Streamlit 文档**: https://docs.streamlit.io/

---

## ✅ 部署检查清单

- [ ] 服务器已购买并启动
- [ ] 已通过 SSH 连接到服务器
- [ ] Python 环境已安装
- [ ] 依赖包已安装
- [ ] 代码已上传到服务器
- [ ] Streamlit 配置已完成
- [ ] Nginx 已配置并运行
- [ ] Systemd 服务已启动
- [ ] 防火墙已配置
- [ ] 应用可以通过 IP 访问
- [ ] （可选）域名已解析
- [ ] （可选）SSL 证书已配置

---

**祝部署顺利！** 🎉

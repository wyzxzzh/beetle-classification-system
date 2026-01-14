#!/bin/bash

# 阿里云服务器自动部署脚本
# 使用方法: bash deploy_aliyun.sh

set -e

echo "========================================"
echo "  甲壳虫分类教学系统 - 阿里云部署脚本"
echo "========================================"
echo ""

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 检查是否为 root 用户
if [ "$EUID" -ne 0 ]; then 
    echo -e "${RED}请使用 root 用户运行此脚本${NC}"
    exit 1
fi

# 项目配置
PROJECT_DIR="/var/www/beetle-app"
VENV_DIR="$PROJECT_DIR/venv"
SERVICE_NAME="beetle-app"

echo -e "${GREEN}[1/10] 更新系统...${NC}"
apt update && apt upgrade -y

echo -e "${GREEN}[2/10] 安装基础软件...${NC}"
apt install -y python3 python3-pip python3-venv git nginx certbot python3-certbot-nginx

echo -e "${GREEN}[3/10] 创建项目目录...${NC}"
mkdir -p $PROJECT_DIR
chown -R $USER:$USER $PROJECT_DIR

echo -e "${GREEN}[4/10] 创建虚拟环境...${NC}"
cd $PROJECT_DIR
python3 -m venv $VENV_DIR

echo -e "${GREEN}[5/10] 激活虚拟环境并安装依赖...${NC}"
source $VENV_DIR/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

echo -e "${GREEN}[6/10] 配置 Streamlit...${NC}"
mkdir -p .streamlit
cat > .streamlit/config.toml << 'EOF'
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
EOF

echo -e "${GREEN}[7/10] 配置 Nginx...${NC}"
cat > /etc/nginx/sites-available/$SERVICE_NAME << EOF
server {
    listen 80;
    server_name _;

    location / {
        proxy_pass http://127.0.0.1:8501;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection "upgrade";
        
        proxy_connect_timeout 600;
        proxy_send_timeout 600;
        proxy_read_timeout 600;
        send_timeout 600;
    }
}
EOF

ln -sf /etc/nginx/sites-available/$SERVICE_NAME /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default
nginx -t
systemctl restart nginx

echo -e "${GREEN}[8/10] 配置 Systemd 服务...${NC}"
cat > /etc/systemd/system/$SERVICE_NAME.service << EOF
[Unit]
Description=Beetle Classification App
After=network.target

[Service]
User=root
WorkingDirectory=$PROJECT_DIR
Environment="PATH=$VENV_DIR/bin"
ExecStart=$VENV_DIR/bin/streamlit run app.py --server.port=8501
Restart=always

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable $SERVICE_NAME
systemctl start $SERVICE_NAME

echo -e "${GREEN}[9/10] 配置防火墙...${NC}"
ufw --force enable
ufw allow 22/tcp
ufw allow 80/tcp
ufw allow 443/tcp
ufw allow 8501/tcp

echo -e "${GREEN}[10/10] 创建必要的目录...${NC}"
mkdir -p models
mkdir -p .streamlit

echo ""
echo "========================================"
echo -e "${GREEN}部署完成！${NC}"
echo "========================================"
echo ""
echo "项目目录: $PROJECT_DIR"
echo "服务名称: $SERVICE_NAME"
echo ""
echo "常用命令:"
echo "  查看服务状态: sudo systemctl status $SERVICE_NAME"
echo "  重启服务: sudo systemctl restart $SERVICE_NAME"
echo "  查看日志: sudo journalctl -u $SERVICE_NAME -f"
echo "  停止服务: sudo systemctl stop $SERVICE_NAME"
echo ""
echo "下一步:"
echo "  1. 上传代码到 $PROJECT_DIR"
echo "  2. 重启服务: sudo systemctl restart $SERVICE_NAME"
echo "  3. 访问应用: http://你的服务器IP"
echo ""
echo "如需配置域名和 HTTPS，请参考 ALIYUN_DEPLOYMENT.md"
echo "========================================"

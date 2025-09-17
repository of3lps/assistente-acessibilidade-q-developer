#!/bin/bash
# User Data Script para configuração automática da instância EC2
# Assistente de Acessibilidade Visual - Q Developer Quest

set -e

# Variáveis
S3_BUCKET_NAME="${s3_bucket_name}"
AWS_REGION="${aws_region}"
LOG_GROUP_NAME="${log_group_name}"
APP_DIR="/opt/assistente-acessibilidade"
LOG_FILE="/var/log/assistente-setup.log"

# Função de logging
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a $LOG_FILE
}

log "Iniciando configuração do Assistente de Acessibilidade Visual..."

# Atualizar sistema
log "Atualizando sistema..."
apt-get update -y
apt-get upgrade -y

# Instalar dependências do sistema
log "Instalando dependências do sistema..."
apt-get install -y \
    python3 \
    python3-pip \
    python3-venv \
    git \
    wget \
    curl \
    unzip \
    htop \
    nginx \
    supervisor \
    awscli \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    libgstreamer1.0-0 \
    gstreamer1.0-plugins-base \
    gstreamer1.0-plugins-good \
    gstreamer1.0-plugins-bad \
    gstreamer1.0-plugins-ugly \
    gstreamer1.0-libav \
    gstreamer1.0-doc \
    gstreamer1.0-tools \
    espeak \
    espeak-data \
    libespeak1 \
    libespeak-dev \
    festival \
    festvox-kallpc16k

# Instalar NVIDIA drivers para GPU (se disponível)
log "Verificando e instalando drivers NVIDIA..."
if lspci | grep -i nvidia > /dev/null; then
    log "GPU NVIDIA detectada, instalando drivers..."
    apt-get install -y nvidia-driver-470 nvidia-utils-470
    
    # Instalar CUDA toolkit
    wget https://developer.download.nvidia.com/compute/cuda/repos/ubuntu2204/x86_64/cuda-keyring_1.0-1_all.deb
    dpkg -i cuda-keyring_1.0-1_all.deb
    apt-get update
    apt-get install -y cuda-toolkit-11-8
    
    # Configurar PATH para CUDA
    echo 'export PATH=/usr/local/cuda-11.8/bin:$PATH' >> /etc/environment
    echo 'export LD_LIBRARY_PATH=/usr/local/cuda-11.8/lib64:$LD_LIBRARY_PATH' >> /etc/environment
else
    log "GPU NVIDIA não detectada, continuando com CPU..."
fi

# Configurar CloudWatch Agent
log "Configurando CloudWatch Agent..."
wget https://s3.amazonaws.com/amazoncloudwatch-agent/ubuntu/amd64/latest/amazon-cloudwatch-agent.deb
dpkg -i amazon-cloudwatch-agent.deb

# Configuração do CloudWatch Agent
cat > /opt/aws/amazon-cloudwatch-agent/etc/amazon-cloudwatch-agent.json << EOF
{
    "logs": {
        "logs_collected": {
            "files": {
                "collect_list": [
                    {
                        "file_path": "/var/log/assistente-setup.log",
                        "log_group_name": "$LOG_GROUP_NAME",
                        "log_stream_name": "{instance_id}/setup.log"
                    },
                    {
                        "file_path": "/var/log/assistente-app.log",
                        "log_group_name": "$LOG_GROUP_NAME",
                        "log_stream_name": "{instance_id}/app.log"
                    }
                ]
            }
        }
    },
    "metrics": {
        "namespace": "AssistenteAcessibilidade",
        "metrics_collected": {
            "cpu": {
                "measurement": ["cpu_usage_idle", "cpu_usage_iowait", "cpu_usage_user", "cpu_usage_system"],
                "metrics_collection_interval": 60
            },
            "disk": {
                "measurement": ["used_percent"],
                "metrics_collection_interval": 60,
                "resources": ["*"]
            },
            "mem": {
                "measurement": ["mem_used_percent"],
                "metrics_collection_interval": 60
            }
        }
    }
}
EOF

# Iniciar CloudWatch Agent
systemctl enable amazon-cloudwatch-agent
systemctl start amazon-cloudwatch-agent

# Criar usuário para aplicação
log "Criando usuário para aplicação..."
useradd -m -s /bin/bash assistente
usermod -aG sudo assistente

# Criar diretório da aplicação
log "Criando diretório da aplicação..."
mkdir -p $APP_DIR
chown assistente:assistente $APP_DIR

# Clonar repositório (substitua pela URL real)
log "Clonando repositório da aplicação..."
cd $APP_DIR
git clone https://github.com/seu-usuario/assistente-acessibilidade-q-developer.git .
chown -R assistente:assistente $APP_DIR

# Configurar ambiente Python
log "Configurando ambiente Python..."
sudo -u assistente python3 -m venv $APP_DIR/venv
sudo -u assistente $APP_DIR/venv/bin/pip install --upgrade pip

# Instalar dependências Python
log "Instalando dependências Python..."
sudo -u assistente $APP_DIR/venv/bin/pip install -r $APP_DIR/requirements.txt

# Baixar modelo YOLO do S3 (se disponível)
log "Baixando modelo YOLO..."
if aws s3 ls s3://$S3_BUCKET_NAME/models/yolov8n.pt --region $AWS_REGION > /dev/null 2>&1; then
    log "Baixando modelo do S3..."
    aws s3 cp s3://$S3_BUCKET_NAME/models/yolov8n.pt $APP_DIR/yolov8n.pt --region $AWS_REGION
else
    log "Modelo não encontrado no S3, baixando do Ultralytics..."
    sudo -u assistente $APP_DIR/venv/bin/python -c "
from ultralytics import YOLO
model = YOLO('yolov8n.pt')
print('Modelo YOLO baixado com sucesso')
"
    # Fazer upload do modelo para S3
    aws s3 cp $HOME/.cache/ultralytics/yolov8n.pt s3://$S3_BUCKET_NAME/models/yolov8n.pt --region $AWS_REGION
    cp $HOME/.cache/ultralytics/yolov8n.pt $APP_DIR/yolov8n.pt
fi

chown assistente:assistente $APP_DIR/yolov8n.pt

# Configurar Supervisor para gerenciar a aplicação
log "Configurando Supervisor..."
cat > /etc/supervisor/conf.d/assistente-acessibilidade.conf << EOF
[program:assistente-acessibilidade]
command=$APP_DIR/venv/bin/python $APP_DIR/src/assistente_acessibilidade.py
directory=$APP_DIR
user=assistente
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/assistente-app.log
stdout_logfile_maxbytes=10MB
stdout_logfile_backups=5
environment=DISPLAY=":0"
EOF

# Configurar Nginx (para servir interface web se necessário)
log "Configurando Nginx..."
cat > /etc/nginx/sites-available/assistente-acessibilidade << EOF
server {
    listen 80;
    server_name _;
    
    location / {
        proxy_pass http://127.0.0.1:8080;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }
    
    location /health {
        access_log off;
        return 200 "healthy\n";
        add_header Content-Type text/plain;
    }
}
EOF

# Ativar site Nginx
ln -sf /etc/nginx/sites-available/assistente-acessibilidade /etc/nginx/sites-enabled/
rm -f /etc/nginx/sites-enabled/default

# Testar configuração Nginx
nginx -t

# Configurar firewall
log "Configurando firewall..."
ufw allow ssh
ufw allow http
ufw allow https
ufw allow 8080
ufw --force enable

# Configurar logrotate
log "Configurando logrotate..."
cat > /etc/logrotate.d/assistente-acessibilidade << EOF
/var/log/assistente-*.log {
    daily
    missingok
    rotate 7
    compress
    delaycompress
    notifempty
    create 644 assistente assistente
    postrotate
        supervisorctl restart assistente-acessibilidade
    endscript
}
EOF

# Configurar cron para limpeza automática
log "Configurando cron para limpeza..."
cat > /etc/cron.daily/assistente-cleanup << 'EOF'
#!/bin/bash
# Limpeza automática de logs antigos e cache
find /tmp -name "*.tmp" -mtime +7 -delete
find /var/log -name "*.log.*" -mtime +30 -delete
docker system prune -f > /dev/null 2>&1 || true
EOF

chmod +x /etc/cron.daily/assistente-cleanup

# Criar script de monitoramento
log "Criando script de monitoramento..."
cat > $APP_DIR/monitor.sh << 'EOF'
#!/bin/bash
# Script de monitoramento do sistema

LOG_FILE="/var/log/assistente-monitor.log"

log_metric() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" >> $LOG_FILE
}

# Verificar uso de CPU
CPU_USAGE=$(top -bn1 | grep "Cpu(s)" | awk '{print $2}' | awk -F'%' '{print $1}')
log_metric "CPU Usage: ${CPU_USAGE}%"

# Verificar uso de memória
MEM_USAGE=$(free | grep Mem | awk '{printf("%.2f", $3/$2 * 100.0)}')
log_metric "Memory Usage: ${MEM_USAGE}%"

# Verificar uso de disco
DISK_USAGE=$(df -h / | awk 'NR==2 {print $5}')
log_metric "Disk Usage: $DISK_USAGE"

# Verificar se a aplicação está rodando
if pgrep -f "assistente_acessibilidade.py" > /dev/null; then
    log_metric "Application Status: Running"
else
    log_metric "Application Status: Not Running - Restarting..."
    supervisorctl restart assistente-acessibilidade
fi

# Enviar métricas para CloudWatch
aws cloudwatch put-metric-data \
    --namespace "AssistenteAcessibilidade" \
    --metric-data MetricName=CPUUsage,Value=$CPU_USAGE,Unit=Percent \
    --region $AWS_REGION > /dev/null 2>&1

aws cloudwatch put-metric-data \
    --namespace "AssistenteAcessibilidade" \
    --metric-data MetricName=MemoryUsage,Value=$MEM_USAGE,Unit=Percent \
    --region $AWS_REGION > /dev/null 2>&1
EOF

chmod +x $APP_DIR/monitor.sh
chown assistente:assistente $APP_DIR/monitor.sh

# Adicionar monitoramento ao cron
echo "*/5 * * * * assistente $APP_DIR/monitor.sh" >> /etc/crontab

# Reiniciar serviços
log "Reiniciando serviços..."
systemctl reload supervisor
systemctl restart nginx
systemctl enable supervisor
systemctl enable nginx

# Aguardar um pouco antes de iniciar a aplicação
sleep 10

# Iniciar aplicação
log "Iniciando aplicação..."
supervisorctl reread
supervisorctl update
supervisorctl start assistente-acessibilidade

# Verificar status dos serviços
log "Verificando status dos serviços..."
systemctl status nginx --no-pager
supervisorctl status

# Configurar auto-update do sistema
log "Configurando auto-update..."
echo 'APT::Periodic::Update-Package-Lists "1";' > /etc/apt/apt.conf.d/20auto-upgrades
echo 'APT::Periodic::Unattended-Upgrade "1";' >> /etc/apt/apt.conf.d/20auto-upgrades

# Criar arquivo de status de inicialização
echo "Setup completed at $(date)" > /var/log/setup-complete.flag

log "Configuração concluída com sucesso!"
log "Aplicação disponível em: http://$(curl -s http://169.254.169.254/latest/meta-data/public-ipv4)"
log "Logs da aplicação: /var/log/assistente-app.log"
log "Monitoramento: $APP_DIR/monitor.sh"

# Enviar notificação de conclusão (opcional)
aws sns publish \
    --topic-arn "arn:aws:sns:$AWS_REGION:$(aws sts get-caller-identity --query Account --output text):assistente-notifications" \
    --message "Assistente de Acessibilidade Visual configurado com sucesso na instância $(curl -s http://169.254.169.254/latest/meta-data/instance-id)" \
    --region $AWS_REGION > /dev/null 2>&1 || log "SNS notification failed (topic may not exist)"

log "Script de inicialização finalizado."
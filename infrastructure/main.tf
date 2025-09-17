# Assistente de Acessibilidade Visual - Q Developer Quest
# Infraestrutura como Código (Terraform) para AWS

terraform {
  required_version = ">= 1.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

# Configuração do provider AWS
provider "aws" {
  region = var.aws_region
  
  default_tags {
    tags = {
      Project     = "assistente-acessibilidade-visual"
      Environment = var.environment
      ManagedBy   = "terraform"
      Owner       = "q-developer-quest"
      Purpose     = "accessibility-ai-assistant"
    }
  }
}

# Variáveis
variable "aws_region" {
  description = "Região AWS para deploy"
  type        = string
  default     = "us-east-1"
}

variable "environment" {
  description = "Ambiente (dev, staging, prod)"
  type        = string
  default     = "dev"
}

variable "instance_type" {
  description = "Tipo de instância EC2"
  type        = string
  default     = "g4dn.xlarge"
}

variable "key_pair_name" {
  description = "Nome do key pair para acesso SSH"
  type        = string
  default     = "assistente-acessibilidade-key"
}

# Data sources
data "aws_availability_zones" "available" {
  state = "available"
}

data "aws_ami" "ubuntu" {
  most_recent = true
  owners      = ["099720109477"] # Canonical

  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd/ubuntu-22.04-lts-*"]
  }

  filter {
    name   = "virtualization-type"
    values = ["hvm"]
  }

  filter {
    name   = "architecture"
    values = ["x86_64"]
  }
}

# VPC
resource "aws_vpc" "main" {
  cidr_block           = "10.0.0.0/16"
  enable_dns_hostnames = true
  enable_dns_support   = true

  tags = {
    Name = "assistente-acessibilidade-vpc"
  }
}

# Internet Gateway
resource "aws_internet_gateway" "main" {
  vpc_id = aws_vpc.main.id

  tags = {
    Name = "assistente-acessibilidade-igw"
  }
}

# Subnet pública
resource "aws_subnet" "public" {
  vpc_id                  = aws_vpc.main.id
  cidr_block              = "10.0.1.0/24"
  availability_zone       = data.aws_availability_zones.available.names[0]
  map_public_ip_on_launch = true

  tags = {
    Name = "assistente-acessibilidade-public-subnet"
  }
}

# Route table
resource "aws_route_table" "public" {
  vpc_id = aws_vpc.main.id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.main.id
  }

  tags = {
    Name = "assistente-acessibilidade-public-rt"
  }
}

# Route table association
resource "aws_route_table_association" "public" {
  subnet_id      = aws_subnet.public.id
  route_table_id = aws_route_table.public.id
}

# Security Group
resource "aws_security_group" "assistente_sg" {
  name_prefix = "assistente-acessibilidade-"
  vpc_id      = aws_vpc.main.id

  # SSH
  ingress {
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
    description = "SSH access"
  }

  # HTTP
  ingress {
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
    description = "HTTP access"
  }

  # HTTPS
  ingress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
    description = "HTTPS access"
  }

  # Aplicação (porta customizada)
  ingress {
    from_port   = 8080
    to_port     = 8080
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
    description = "Application access"
  }

  # Saída irrestrita
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
    description = "All outbound traffic"
  }

  tags = {
    Name = "assistente-acessibilidade-sg"
  }
}

# IAM Role para EC2
resource "aws_iam_role" "ec2_role" {
  name = "assistente-acessibilidade-ec2-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "ec2.amazonaws.com"
        }
      }
    ]
  })

  tags = {
    Name = "assistente-acessibilidade-ec2-role"
  }
}

# IAM Policy para S3 e CloudWatch
resource "aws_iam_role_policy" "ec2_policy" {
  name = "assistente-acessibilidade-ec2-policy"
  role = aws_iam_role.ec2_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "s3:GetObject",
          "s3:PutObject",
          "s3:DeleteObject",
          "s3:ListBucket"
        ]
        Resource = [
          aws_s3_bucket.models.arn,
          "${aws_s3_bucket.models.arn}/*"
        ]
      },
      {
        Effect = "Allow"
        Action = [
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:PutLogEvents",
          "logs:DescribeLogStreams",
          "logs:DescribeLogGroups"
        ]
        Resource = "*"
      },
      {
        Effect = "Allow"
        Action = [
          "cloudwatch:PutMetricData",
          "cloudwatch:GetMetricStatistics",
          "cloudwatch:ListMetrics"
        ]
        Resource = "*"
      }
    ]
  })
}

# Instance Profile
resource "aws_iam_instance_profile" "ec2_profile" {
  name = "assistente-acessibilidade-ec2-profile"
  role = aws_iam_role.ec2_role.name
}

# S3 Bucket para modelos e dados
resource "aws_s3_bucket" "models" {
  bucket = "assistente-acessibilidade-models-${random_string.bucket_suffix.result}"

  tags = {
    Name        = "assistente-acessibilidade-models"
    Purpose     = "AI models and data storage"
    Environment = var.environment
  }
}

resource "random_string" "bucket_suffix" {
  length  = 8
  special = false
  upper   = false
}

# S3 Bucket versioning
resource "aws_s3_bucket_versioning" "models_versioning" {
  bucket = aws_s3_bucket.models.id
  versioning_configuration {
    status = "Enabled"
  }
}

# S3 Bucket encryption
resource "aws_s3_bucket_server_side_encryption_configuration" "models_encryption" {
  bucket = aws_s3_bucket.models.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

# S3 Bucket public access block
resource "aws_s3_bucket_public_access_block" "models_pab" {
  bucket = aws_s3_bucket.models.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# CloudWatch Log Group
resource "aws_cloudwatch_log_group" "assistente_logs" {
  name              = "/aws/ec2/assistente-acessibilidade"
  retention_in_days = 14

  tags = {
    Name        = "assistente-acessibilidade-logs"
    Environment = var.environment
  }
}

# User Data Script
locals {
  user_data = base64encode(templatefile("${path.module}/user_data.sh", {
    s3_bucket_name = aws_s3_bucket.models.bucket
    aws_region     = var.aws_region
    log_group_name = aws_cloudwatch_log_group.assistente_logs.name
  }))
}

# EC2 Instance
resource "aws_instance" "assistente_server" {
  ami                    = data.aws_ami.ubuntu.id
  instance_type          = var.instance_type
  key_name               = var.key_pair_name
  vpc_security_group_ids = [aws_security_group.assistente_sg.id]
  subnet_id              = aws_subnet.public.id
  iam_instance_profile   = aws_iam_instance_profile.ec2_profile.name

  user_data = local.user_data

  root_block_device {
    volume_type = "gp3"
    volume_size = 100
    encrypted   = true
  }

  tags = {
    Name        = "assistente-acessibilidade-server"
    Environment = var.environment
    Purpose     = "AI processing server"
  }

  # Aguardar criação do S3 bucket
  depends_on = [aws_s3_bucket.models]
}

# Application Load Balancer (para produção)
resource "aws_lb" "assistente_alb" {
  count              = var.environment == "prod" ? 1 : 0
  name               = "assistente-acessibilidade-alb"
  internal           = false
  load_balancer_type = "application"
  security_groups    = [aws_security_group.assistente_sg.id]
  subnets            = [aws_subnet.public.id]

  enable_deletion_protection = false

  tags = {
    Name        = "assistente-acessibilidade-alb"
    Environment = var.environment
  }
}

# Target Group
resource "aws_lb_target_group" "assistente_tg" {
  count    = var.environment == "prod" ? 1 : 0
  name     = "assistente-acessibilidade-tg"
  port     = 8080
  protocol = "HTTP"
  vpc_id   = aws_vpc.main.id

  health_check {
    enabled             = true
    healthy_threshold   = 2
    interval            = 30
    matcher             = "200"
    path                = "/health"
    port                = "traffic-port"
    protocol            = "HTTP"
    timeout             = 5
    unhealthy_threshold = 2
  }

  tags = {
    Name        = "assistente-acessibilidade-tg"
    Environment = var.environment
  }
}

# Target Group Attachment
resource "aws_lb_target_group_attachment" "assistente_tg_attachment" {
  count            = var.environment == "prod" ? 1 : 0
  target_group_arn = aws_lb_target_group.assistente_tg[0].arn
  target_id        = aws_instance.assistente_server.id
  port             = 8080
}

# ALB Listener
resource "aws_lb_listener" "assistente_listener" {
  count             = var.environment == "prod" ? 1 : 0
  load_balancer_arn = aws_lb.assistente_alb[0].arn
  port              = "80"
  protocol          = "HTTP"

  default_action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.assistente_tg[0].arn
  }
}

# Outputs
output "instance_public_ip" {
  description = "IP público da instância EC2"
  value       = aws_instance.assistente_server.public_ip
}

output "instance_public_dns" {
  description = "DNS público da instância EC2"
  value       = aws_instance.assistente_server.public_dns
}

output "s3_bucket_name" {
  description = "Nome do bucket S3 para modelos"
  value       = aws_s3_bucket.models.bucket
}

output "cloudwatch_log_group" {
  description = "Nome do grupo de logs CloudWatch"
  value       = aws_cloudwatch_log_group.assistente_logs.name
}

output "load_balancer_dns" {
  description = "DNS do Load Balancer (apenas produção)"
  value       = var.environment == "prod" ? aws_lb.assistente_alb[0].dns_name : "N/A - Ambiente de desenvolvimento"
}

output "ssh_command" {
  description = "Comando SSH para conectar à instância"
  value       = "ssh -i ${var.key_pair_name}.pem ubuntu@${aws_instance.assistente_server.public_ip}"
}
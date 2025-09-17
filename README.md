# 🦾 Assistente de Acessibilidade Visual - Q Developer Quest

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Q Developer](https://img.shields.io/badge/Built%20with-Amazon%20Q%20Developer-orange.svg)](https://aws.amazon.com/q/developer/)

> **Projeto desenvolvido para o Q Developer Quest - TDC 2025**  
> Tag: `q-developer-quest-tdc-2025`

## 🎯 Problema que Inspirou a Ideia

A **deficiência visual** afeta mais de 285 milhões de pessoas no mundo, sendo que 39 milhões são cegas e 246 milhões têm baixa visão. No Brasil, são mais de 6,5 milhões de pessoas com algum grau de deficiência visual.

O principal desafio enfrentado por essas pessoas é a **navegação independente** em ambientes desconhecidos ou dinâmicos. Situações cotidianas como:
- Atravessar ruas com segurança
- Identificar obstáculos no caminho
- Reconhecer veículos se aproximando
- Localizar objetos e pessoas ao redor

Inspirados por essa necessidade real, desenvolvemos um **assistente de acessibilidade visual** que funciona como "olhos digitais", detectando objetos em tempo real e fornecendo feedback sonoro em português para promover maior independência e segurança.

## 🚀 Como a Solução Foi Construída

### Tecnologias Utilizadas
- **YOLO v8** (Ultralytics) - Detecção de objetos em tempo real
- **OpenCV** - Processamento de vídeo e interface visual
- **pyttsx3** - Síntese de voz em português brasileiro
- **NumPy** - Processamento numérico otimizado
- **Threading** - Processamento paralelo para melhor performance
- **Python 3.8+** - Linguagem principal

### Arquitetura da Solução

```mermaid
graph TD
    A[Câmera] --> B[Captura de Frame]
    B --> C[YOLO v8 Detection]
    C --> D[Processamento de Detecções]
    D --> E[Cálculo de Posição]
    D --> F[Estimativa de Distância]
    E --> G[Geração de Mensagem]
    F --> G
    G --> H[Síntese de Voz]
    G --> I[Interface Visual]
    H --> J[Feedback Sonoro]
    I --> K[Exibição na Tela]
```

### Algoritmos Proprietários

1. **Cálculo de Posição**: Divide a tela em 3 zonas (esquerda, centro, direita)
2. **Estimativa de Distância**: Baseada na área relativa do objeto detectado
3. **Priorização de Anúncios**: Objetos mais próximos têm prioridade
4. **Controle de Frequência**: Evita spam sonoro com cooldown inteligente

## 📋 Instruções para Rodar

### Pré-requisitos
- Python 3.8 ou superior
- Webcam conectada
- Windows (para síntese de voz nativa)
- 4GB RAM mínimo

### 1. Clone o repositório
```bash
git clone https://github.com/seu-usuario/assistente-acessibilidade-q-developer.git
cd assistente-acessibilidade-q-developer
```

### 2. Instale as dependências
```bash
pip install -r requirements.txt
```

### 3. Execute o sistema
```bash
python src/assistente_acessibilidade.py
```

### 4. Execute os testes
```bash
python -m pytest tests/ -v
```

## 📸 Screenshot do Projeto Rodando

![Assistente em Funcionamento](docs/screenshot-funcionando.png)

*Interface mostrando detecção em tempo real com caixas coloridas indicando proximidade dos objetos*

## 🛠️ Próximos Passos

### Melhorias Técnicas
- [ ] **Integração com NPU Snapdragon** para processamento mais eficiente
- [ ] **Detecção de semáforos** com reconhecimento de cores (vermelho/verde)
- [ ] **Navegação GPS** com instruções de voz
- [ ] **Reconhecimento facial** para identificar pessoas conhecidas
- [ ] **Detecção de texto** em placas e sinalizações

### Funcionalidades Avançadas
- [ ] **App mobile** para dispositivos Android/iOS
- [ ] **Integração com óculos inteligentes**
- [ ] **Modo noturno** com visão infravermelha
- [ ] **Conectividade IoT** com semáforos inteligentes
- [ ] **Machine Learning personalizado** para ambientes específicos

### Acessibilidade
- [ ] **Múltiplos idiomas** de síntese de voz
- [ ] **Feedback tátil** via vibração
- [ ] **Comandos de voz** para controle hands-free
- [ ] **Integração com bengalas inteligentes**

## 🤖 Prompts Utilizados com Amazon Q Developer

### 1. Estruturação Inicial do Projeto
```
"Crie uma estrutura de projeto Python para um assistente de acessibilidade visual que detecta objetos usando YOLO e fornece feedback sonoro. Inclua arquivos de configuração, testes e documentação."
```

### 2. Implementação da Detecção de Objetos
```
"Implemente uma classe para detecção de objetos usando YOLO v8 que processe frames de vídeo em tempo real e calcule posição (esquerda/direita/centro) e distância (próximo/distante) dos objetos detectados."
```

### 3. Sistema de Síntese de Voz
```
"Crie um sistema de síntese de voz em português que anuncie objetos detectados com controle de frequência para evitar spam sonoro. Use threading para não bloquear o processamento de vídeo."
```

### 4. Testes Automatizados
```
"Gere testes unitários e de integração para o sistema de detecção de objetos, incluindo mocks para câmera e validação de algoritmos de posição e distância."
```

### 5. Infraestrutura como Código
```
"Crie templates Terraform para deploy na AWS usando EC2 com GPU para processamento de IA, S3 para armazenamento de modelos e CloudWatch para monitoramento."
```

### 6. Documentação e Diagramas
```
"Gere documentação completa incluindo diagramas de arquitetura em Mermaid, estimativas de custo AWS e instruções de deployment para o projeto de acessibilidade visual."
```

### 7. Configuração de CI/CD
```
"Configure GitHub Actions para CI/CD com testes automatizados, análise de código e deploy automático na AWS usando os templates Terraform criados."
```

### 8. Otimizações de Performance
```
"Otimize o código para melhor performance, incluindo processamento paralelo, cache de modelos YOLO e redução de latência na detecção de objetos."
```

## 💰 Estimativa de Custo AWS

### Ambiente de Desenvolvimento
| Serviço | Configuração | Custo Mensal (USD) |
|---------|-------------|-------------------|
| EC2 g4dn.xlarge | 4 vCPU, 16GB RAM, GPU | $152.64 |
| EBS gp3 | 100GB storage | $8.00 |
| S3 Standard | 10GB modelos | $0.23 |
| CloudWatch | Logs e métricas | $5.00 |
| **Total Desenvolvimento** | | **$165.87** |

### Ambiente de Produção
| Serviço | Configuração | Custo Mensal (USD) |
|---------|-------------|-------------------|
| EC2 g4dn.2xlarge | 8 vCPU, 32GB RAM, GPU | $305.28 |
| Application Load Balancer | | $16.20 |
| EBS gp3 | 200GB storage | $16.00 |
| S3 Standard | 50GB modelos/dados | $1.15 |
| CloudWatch | Logs e métricas | $15.00 |
| Data Transfer | 100GB/mês | $9.00 |
| **Total Produção** | | **$362.63** |

### Estimativa Anual
- **Desenvolvimento**: $1,990.44
- **Produção**: $4,351.56
- **Total Anual**: $6,342.00

*Custos baseados na região us-east-1. Valores podem variar conforme uso real e otimizações implementadas.*

## 📊 Configuração do Amazon Q Developer

### Configuração no Repositório
```json
{
  "amazonq": {
    "version": "1.0",
    "features": {
      "codeGeneration": true,
      "codeReview": true,
      "testing": true,
      "documentation": true,
      "infrastructure": true
    },
    "languages": ["python"],
    "frameworks": ["opencv", "ultralytics", "pytest"],
    "cloudServices": ["ec2", "s3", "cloudwatch"],
    "codeStyle": {
      "formatter": "black",
      "linter": "flake8",
      "maxLineLength": 88
    }
  }
}
```

### Servidor MCP Configurado
- **Servidor**: `filesystem-mcp`
- **Função**: Gerenciamento de arquivos e estrutura do projeto
- **Configuração**: Acesso aos diretórios `src/`, `tests/`, `docs/` e `infrastructure/`

## 🏆 Etapas da Competição Atendidas

### ✅ Etapa 1: Bolsinha AWS
- [x] Projeto gerado com Amazon Q Developer
- [x] Repositório público no GitHub
- [x] Tag `q-developer-quest-tdc-2025`
- [x] README.md com screenshot
- [x] Lista de prompts utilizados

### ✅ Etapa 2: Mochilinha AWS
- [x] Diagrama de arquitetura (Mermaid)
- [x] Testes automatizados (unitários e integração)

### ✅ Etapa 3: Garrafa + Toalha AWS
- [x] Servidor MCP configurado
- [x] Configuração Amazon Q Developer
- [x] IaC com Terraform para AWS

### ✅ Etapa 4: Camiseta Capivara AWS
- [x] Estimativa de custo detalhada

### 🎯 Etapa 5: AWS Cloud Drops
- [ ] Aguardando avaliação para top 3

## 📄 Licença

Este projeto está licenciado sob a **MIT License** - veja o arquivo [LICENSE](LICENSE) para detalhes.

## 🤝 Contribuição

Contribuições são bem-vindas! Por favor, leia as [diretrizes de contribuição](CONTRIBUTING.md) antes de submeter pull requests.

## 📞 Contato

- **Desenvolvedor**: Seu Nome
- **E-mail**: seu.email@exemplo.com
- **LinkedIn**: [Seu LinkedIn](https://linkedin.com/in/seu-perfil)

---

**"Transformando visão artificial em independência real"** 🦾

*Desenvolvido com ❤️ e Amazon Q Developer para a comunidade de pessoas com deficiência visual.*
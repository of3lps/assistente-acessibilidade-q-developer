# Arquitetura do Sistema - Assistente de Acessibilidade Visual

## Visão Geral

O Assistente de Acessibilidade Visual é um sistema de inteligência artificial projetado para auxiliar pessoas com deficiência visual através de detecção de objetos em tempo real e feedback sonoro em português brasileiro.

## Diagrama de Arquitetura

```mermaid
graph TB
    subgraph "Entrada de Dados"
        A[Câmera/Webcam] --> B[Captura de Frame]
        B --> C[Pré-processamento]
    end
    
    subgraph "Processamento de IA"
        C --> D[YOLO v8 Model]
        D --> E[Detecção de Objetos]
        E --> F[Filtro de Confiança]
        F --> G[Classificação PT-BR]
    end
    
    subgraph "Análise Espacial"
        G --> H[Cálculo de Posição]
        G --> I[Estimativa de Distância]
        H --> J[Algoritmo de Priorização]
        I --> J
    end
    
    subgraph "Saída de Dados"
        J --> K[Geração de Mensagem]
        K --> L[Síntese de Voz TTS]
        K --> M[Interface Visual]
        L --> N[Feedback Sonoro]
        M --> O[Exibição na Tela]
    end
    
    subgraph "Controle de Sistema"
        P[Controle de Frequência] --> L
        Q[Threading Manager] --> L
        R[Configurações] --> D
    end
    
    style A fill:#e1f5fe
    style D fill:#f3e5f5
    style L fill:#e8f5e8
    style M fill:#fff3e0
```

## Componentes Principais

### 1. Sistema de Captura (Input Layer)

#### Câmera/Webcam
- **Função**: Captura de vídeo em tempo real
- **Resolução**: 640x480 (otimizada para performance)
- **FPS**: 30 fps (captura) / 6 fps (processamento)
- **Formato**: RGB colorido

#### Pré-processamento
- **Redimensionamento**: Ajuste automático para modelo YOLO
- **Normalização**: Conversão de valores de pixel
- **Otimização**: Redução de ruído e melhoria de contraste

### 2. Sistema de Detecção (AI Layer)

#### YOLO v8 Model
```python
# Configuração do modelo
model = YOLO('yolov8n.pt')
confidence_threshold = 0.4
classes_supported = [
    'person', 'car', 'truck', 'bus', 
    'bicycle', 'motorcycle', 'traffic light'
]
```

#### Pipeline de Detecção
1. **Inferência**: Execução do modelo YOLO
2. **Filtro de Confiança**: Remoção de detecções com baixa confiança
3. **Mapeamento de Classes**: Tradução para português
4. **Validação**: Verificação de classes suportadas

### 3. Sistema de Análise Espacial (Processing Layer)

#### Cálculo de Posição
```python
def calculate_position(x1, x2, width):
    center_x = (x1 + x2) // 2
    if center_x < width // 3:
        return "esquerda"
    elif center_x > 2 * width // 3:
        return "direita"
    else:
        return "frente"
```

#### Estimativa de Distância
```python
def calculate_distance(bbox, frame_size):
    area = (bbox[2] - bbox[0]) * (bbox[3] - bbox[1])
    area_ratio = area / (frame_size[0] * frame_size[1])
    
    if area_ratio > 0.15:
        return "muito próximo"
    elif area_ratio > 0.05:
        return "próximo"
    else:
        return "distante"
```

#### Algoritmo de Priorização
- **Critério Principal**: Proximidade (área relativa)
- **Critério Secundário**: Posição central
- **Limite**: Máximo 2 anúncios simultâneos

### 4. Sistema de Saída (Output Layer)

#### Síntese de Voz (TTS)
- **Engine**: pyttsx3 (Windows nativo)
- **Idioma**: Português brasileiro
- **Velocidade**: 150 palavras/minuto
- **Controle de Frequência**: Cooldown de 2 segundos

#### Interface Visual
- **Caixas de Detecção**: Coloridas por proximidade
  - 🔴 Vermelho: Muito próximo
  - 🟠 Laranja: Próximo  
  - 🟢 Verde: Distante
- **Labels**: Nome do objeto + confiança
- **Informações**: Posição e distância

### 5. Sistema de Controle (Control Layer)

#### Threading Manager
```python
# Estrutura de threads
main_thread: Captura e exibição
detection_thread: Processamento YOLO (a cada 5 frames)
voice_thread: Síntese de voz (assíncrona)
```

#### Controle de Performance
- **Otimização de Frames**: Processamento intercalado
- **Gerenciamento de Memória**: Limpeza automática
- **Monitoramento**: Logs de performance

## Fluxo de Dados

### 1. Captura e Pré-processamento
```
Câmera → Frame (640x480) → Normalização → Buffer
```

### 2. Detecção e Análise
```
Buffer → YOLO v8 → Detecções → Filtro → Análise Espacial
```

### 3. Geração de Saída
```
Análise → Priorização → Mensagem → TTS + Interface
```

### 4. Controle de Qualidade
```
Performance Monitor → Ajuste Dinâmico → Otimização
```

## Padrões de Design Utilizados

### 1. Strategy Pattern
- **Aplicação**: Diferentes algoritmos de detecção
- **Benefício**: Flexibilidade para trocar modelos de IA

### 2. Observer Pattern
- **Aplicação**: Notificação de novas detecções
- **Benefício**: Desacoplamento entre detecção e saída

### 3. Factory Pattern
- **Aplicação**: Criação de detectores específicos
- **Benefício**: Extensibilidade para novos tipos

### 4. Singleton Pattern
- **Aplicação**: Gerenciador de configurações
- **Benefício**: Consistência global de configurações

## Requisitos de Performance

### Hardware Mínimo
- **CPU**: Intel i5 ou AMD Ryzen 5
- **RAM**: 4GB (8GB recomendado)
- **GPU**: Opcional (NVIDIA GTX 1050+)
- **Câmera**: USB 2.0+ ou integrada

### Hardware Recomendado
- **CPU**: Intel i7 ou AMD Ryzen 7
- **RAM**: 16GB
- **GPU**: NVIDIA RTX 3060+
- **Câmera**: USB 3.0 com 1080p

### Métricas de Performance
- **Latência**: < 200ms por detecção
- **FPS de Processamento**: 6 fps
- **Uso de CPU**: < 70% (sem GPU)
- **Uso de Memória**: < 2GB

## Escalabilidade e Extensibilidade

### Extensões Planejadas
1. **Novos Modelos**: YOLOv9, DETR, EfficientDet
2. **Múltiplas Câmeras**: Visão 360°
3. **Detecção de Texto**: OCR integrado
4. **Reconhecimento Facial**: Identificação de pessoas

### Otimizações Futuras
1. **Quantização**: Redução de precisão para velocidade
2. **Pruning**: Remoção de neurônios desnecessários
3. **TensorRT**: Otimização para GPUs NVIDIA
4. **ONNX**: Compatibilidade multiplataforma

## Segurança e Privacidade

### Medidas de Segurança
- **Processamento Local**: Sem envio de dados para nuvem
- **Criptografia**: Logs e configurações protegidos
- **Validação de Entrada**: Sanitização de dados de câmera
- **Controle de Acesso**: Permissões mínimas necessárias

### Privacidade
- **Sem Armazenamento**: Frames processados em tempo real
- **Anonimização**: Remoção de dados identificáveis
- **Consentimento**: Notificação de uso de câmera
- **Auditoria**: Logs de acesso e uso

## Monitoramento e Observabilidade

### Métricas Coletadas
- **Performance**: FPS, latência, uso de recursos
- **Qualidade**: Taxa de detecção, falsos positivos
- **Uso**: Tempo de sessão, objetos detectados
- **Erros**: Falhas de câmera, exceções de modelo

### Alertas Configurados
- **Alta Latência**: > 500ms
- **Uso de Memória**: > 80%
- **Falhas de Detecção**: > 10% em 5 minutos
- **Indisponibilidade**: Câmera desconectada

Esta arquitetura garante um sistema robusto, escalável e eficiente para auxiliar pessoas com deficiência visual em sua navegação e percepção do ambiente.
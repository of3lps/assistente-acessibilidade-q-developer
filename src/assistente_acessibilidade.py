"""
Assistente de Acessibilidade Visual - Q Developer Quest
Sistema de IA para detecção de objetos e feedback sonoro para pessoas com deficiência visual.

Desenvolvido com Amazon Q Developer para TDC 2025
"""

import cv2
import numpy as np
import pyttsx3
import time
import threading
import logging
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from ultralytics import YOLO

# Configuração de logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class Detection:
    """Classe para representar uma detecção de objeto."""
    name: str
    position: str
    distance: str
    bbox: Tuple[int, int, int, int]
    confidence: float
    area_ratio: float

class VoiceAssistant:
    """Sistema de síntese de voz com controle de frequência."""
    
    def __init__(self, rate: int = 150, cooldown: float = 2.0):
        """
        Inicializa o assistente de voz.
        
        Args:
            rate: Velocidade da fala (palavras por minuto)
            cooldown: Tempo mínimo entre anúncios (segundos)
        """
        self.tts = pyttsx3.init()
        self.tts.setProperty('rate', rate)
        self.speaking = False
        self.last_announcement = 0
        self.cooldown = cooldown
        
        # Configurar voz em português se disponível
        voices = self.tts.getProperty('voices')
        for voice in voices:
            if 'portuguese' in voice.name.lower() or 'brasil' in voice.name.lower():
                self.tts.setProperty('voice', voice.id)
                break
    
    def speak(self, text: str) -> None:
        """
        Anuncia texto com controle de frequência.
        
        Args:
            text: Texto para ser falado
        """
        current_time = time.time()
        if current_time - self.last_announcement > self.cooldown and not self.speaking:
            self.last_announcement = current_time
            threading.Thread(target=self._do_speak, args=(text,), daemon=True).start()
    
    def _do_speak(self, text: str) -> None:
        """Executa a síntese de voz em thread separada."""
        self.speaking = True
        try:
            logger.info(f"VOZ: {text}")
            self.tts.say(text)
            self.tts.runAndWait()
        except Exception as e:
            logger.error(f"Erro na síntese de voz: {e}")
        finally:
            self.speaking = False

class ObjectDetector:
    """Sistema de detecção de objetos usando YOLO v8."""
    
    def __init__(self, model_path: str = 'yolov8n.pt', confidence_threshold: float = 0.4):
        """
        Inicializa o detector de objetos.
        
        Args:
            model_path: Caminho para o modelo YOLO
            confidence_threshold: Limiar de confiança para detecções
        """
        logger.info("Carregando modelo YOLO...")
        self.model = YOLO(model_path)
        self.confidence_threshold = confidence_threshold
        
        # Mapeamento de classes para português
        self.classes_pt = {
            'person': 'pessoa',
            'car': 'carro',
            'truck': 'caminhão',
            'bus': 'ônibus',
            'bicycle': 'bicicleta',
            'motorcycle': 'moto',
            'traffic light': 'semáforo',
            'chair': 'cadeira',
            'dog': 'cachorro',
            'cat': 'gato',
            'bottle': 'garrafa',
            'cup': 'copo',
            'book': 'livro',
            'laptop': 'notebook',
            'cell phone': 'celular'
        }
    
    def detect_objects(self, frame: np.ndarray) -> List[Detection]:
        """
        Detecta objetos no frame e calcula posição e distância.
        
        Args:
            frame: Frame de vídeo para análise
            
        Returns:
            Lista de detecções ordenadas por proximidade
        """
        results = self.model(frame, verbose=False)
        detections = []
        h, w = frame.shape[:2]
        
        for result in results:
            boxes = result.boxes
            if boxes is not None:
                for box in boxes:
                    conf = float(box.conf[0])
                    if conf > self.confidence_threshold:
                        cls_id = int(box.cls[0])
                        class_name = self.model.names[cls_id]
                        
                        if class_name in self.classes_pt:
                            x1, y1, x2, y2 = map(int, box.xyxy[0])
                            
                            # Calcular posição relativa
                            position = self._calculate_position(x1, x2, w)
                            
                            # Calcular distância baseada na área
                            distance = self._calculate_distance(x1, y1, x2, y2, w, h)
                            
                            # Calcular área relativa
                            area = (x2 - x1) * (y2 - y1)
                            area_ratio = area / (w * h)
                            
                            detections.append(Detection(
                                name=self.classes_pt[class_name],
                                position=position,
                                distance=distance,
                                bbox=(x1, y1, x2, y2),
                                confidence=conf,
                                area_ratio=area_ratio
                            ))
        
        # Ordenar por proximidade (área relativa)
        return sorted(detections, key=lambda x: x.area_ratio, reverse=True)
    
    def _calculate_position(self, x1: int, x2: int, width: int) -> str:
        """Calcula a posição relativa do objeto (esquerda/centro/direita)."""
        center_x = (x1 + x2) // 2
        if center_x < width // 3:
            return "esquerda"
        elif center_x > 2 * width // 3:
            return "direita"
        else:
            return "frente"
    
    def _calculate_distance(self, x1: int, y1: int, x2: int, y2: int, 
                          width: int, height: int) -> str:
        """Calcula a distância estimada baseada na área do objeto."""
        area = (x2 - x1) * (y2 - y1)
        area_ratio = area / (width * height)
        
        if area_ratio > 0.15:
            return "muito próximo"
        elif area_ratio > 0.05:
            return "próximo"
        else:
            return "distante"

class VisualInterface:
    """Interface visual para exibição das detecções."""
    
    @staticmethod
    def draw_detections(frame: np.ndarray, detections: List[Detection]) -> np.ndarray:
        """
        Desenha as detecções no frame com cores baseadas na distância.
        
        Args:
            frame: Frame original
            detections: Lista de detecções
            
        Returns:
            Frame com detecções desenhadas
        """
        for det in detections:
            x1, y1, x2, y2 = det.bbox
            
            # Cor baseada na distância
            if det.distance == 'muito próximo':
                color = (0, 0, 255)  # Vermelho
            elif det.distance == 'próximo':
                color = (0, 165, 255)  # Laranja
            else:
                color = (0, 255, 0)  # Verde
            
            # Desenhar retângulo
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            
            # Desenhar label
            label = f"{det.name} ({det.confidence:.1f})"
            cv2.putText(frame, label, (x1, y1-10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
            
            # Adicionar informação de posição
            position_label = f"{det.distance} - {det.position}"
            cv2.putText(frame, position_label, (x1, y2+20), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
        
        return frame

class AccessibilityAssistant:
    """Sistema principal do assistente de acessibilidade visual."""
    
    def __init__(self, camera_id: int = 0, model_path: str = 'yolov8n.pt'):
        """
        Inicializa o assistente de acessibilidade.
        
        Args:
            camera_id: ID da câmera (0 para padrão)
            model_path: Caminho para o modelo YOLO
        """
        self.camera_id = camera_id
        self.detector = ObjectDetector(model_path)
        self.voice_assistant = VoiceAssistant()
        self.visual_interface = VisualInterface()
        self.running = False
        
        logger.info("Assistente de Acessibilidade Visual inicializado")
    
    def run(self) -> None:
        """Executa o loop principal do assistente."""
        cap = cv2.VideoCapture(self.camera_id)
        
        if not cap.isOpened():
            logger.error("ERRO: Câmera não disponível")
            return
        
        # Configurar resolução
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        logger.info("Assistente iniciado! Pressione 'q' para sair")
        self.voice_assistant.speak("Assistente de acessibilidade ativado")
        
        self.running = True
        frame_count = 0
        
        try:
            while self.running:
                ret, frame = cap.read()
                if not ret:
                    logger.warning("Falha na captura do frame")
                    break
                
                # Processar detecções a cada 5 frames para otimizar performance
                if frame_count % 5 == 0:
                    detections = self.detector.detect_objects(frame)
                    
                    # Anunciar objetos próximos (máximo 2 por vez)
                    self._announce_detections(detections[:2])
                    
                    # Desenhar detecções no frame
                    frame = self.visual_interface.draw_detections(frame, detections)
                
                # Adicionar informações na tela
                self._add_info_overlay(frame, frame_count)
                
                # Exibir frame
                cv2.imshow('Assistente de Acessibilidade Visual - Q Developer Quest', frame)
                
                # Verificar tecla de saída
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break
                elif key == ord('s'):  # Silenciar/ativar voz
                    self.voice_assistant.cooldown = 0 if self.voice_assistant.cooldown > 0 else 2.0
                    logger.info(f"Voz {'ativada' if self.voice_assistant.cooldown > 0 else 'silenciada'}")
                
                frame_count += 1
                
        except KeyboardInterrupt:
            logger.info("Encerrando por interrupção do usuário...")
        except Exception as e:
            logger.error(f"Erro durante execução: {e}")
        finally:
            self.running = False
            cap.release()
            cv2.destroyAllWindows()
            logger.info("Assistente encerrado")
    
    def _announce_detections(self, detections: List[Detection]) -> None:
        """Anuncia as detecções mais importantes."""
        for det in detections:
            if det.distance in ['muito próximo', 'próximo']:
                message = f"{det.name} {det.distance} na {det.position}"
                self.voice_assistant.speak(message)
                break  # Anunciar apenas o mais próximo
    
    def _add_info_overlay(self, frame: np.ndarray, frame_count: int) -> None:
        """Adiciona informações de overlay no frame."""
        # Informações do sistema
        info_text = [
            "Assistente de Acessibilidade Visual",
            "Q Developer Quest - TDC 2025",
            f"Frame: {frame_count}",
            "Pressione 'q' para sair, 's' para silenciar"
        ]
        
        y_offset = 30
        for i, text in enumerate(info_text):
            cv2.putText(frame, text, (10, y_offset + i * 25), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    
    def stop(self) -> None:
        """Para a execução do assistente."""
        self.running = False

def main():
    """Função principal."""
    try:
        assistant = AccessibilityAssistant()
        assistant.run()
    except Exception as e:
        logger.error(f"Erro fatal: {e}")
        return 1
    return 0

if __name__ == "__main__":
    exit(main())
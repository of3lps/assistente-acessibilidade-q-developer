"""
Testes unitários para o sistema de detecção de objetos.
"""

import pytest
import numpy as np
from unittest.mock import Mock, patch, MagicMock
import sys
import os

# Adicionar src ao path para importar módulos
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from assistente_acessibilidade import ObjectDetector, Detection

class TestObjectDetector:
    """Testes para a classe ObjectDetector."""
    
    @pytest.fixture
    def mock_yolo_model(self):
        """Mock do modelo YOLO."""
        with patch('assistente_acessibilidade.YOLO') as mock_yolo:
            mock_model = Mock()
            mock_model.names = {
                0: 'person',
                1: 'car',
                2: 'truck',
                3: 'bus'
            }
            mock_yolo.return_value = mock_model
            yield mock_model
    
    @pytest.fixture
    def detector(self, mock_yolo_model):
        """Instância do detector para testes."""
        return ObjectDetector('test_model.pt', confidence_threshold=0.5)
    
    def test_init(self, mock_yolo_model):
        """Testa inicialização do detector."""
        detector = ObjectDetector('test_model.pt', confidence_threshold=0.6)
        assert detector.confidence_threshold == 0.6
        assert 'person' in detector.classes_pt
        assert detector.classes_pt['person'] == 'pessoa'
    
    def test_calculate_position_left(self, detector):
        """Testa cálculo de posição à esquerda."""
        position = detector._calculate_position(10, 50, 300)
        assert position == "esquerda"
    
    def test_calculate_position_center(self, detector):
        """Testa cálculo de posição no centro."""
        position = detector._calculate_position(140, 160, 300)
        assert position == "frente"
    
    def test_calculate_position_right(self, detector):
        """Testa cálculo de posição à direita."""
        position = detector._calculate_position(250, 290, 300)
        assert position == "direita"
    
    def test_calculate_distance_very_close(self, detector):
        """Testa cálculo de distância muito próxima."""
        # Área grande (> 15% da tela)
        distance = detector._calculate_distance(0, 0, 200, 150, 400, 300)
        assert distance == "muito próximo"
    
    def test_calculate_distance_close(self, detector):
        """Testa cálculo de distância próxima."""
        # Área média (5-15% da tela)
        distance = detector._calculate_distance(0, 0, 100, 80, 400, 300)
        assert distance == "próximo"
    
    def test_calculate_distance_far(self, detector):
        """Testa cálculo de distância distante."""
        # Área pequena (< 5% da tela)
        distance = detector._calculate_distance(0, 0, 40, 30, 400, 300)
        assert distance == "distante"
    
    def test_detect_objects_empty_frame(self, detector, mock_yolo_model):
        """Testa detecção em frame vazio."""
        # Mock resultado vazio
        mock_result = Mock()
        mock_result.boxes = None
        mock_yolo_model.return_value = [mock_result]
        
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        detections = detector.detect_objects(frame)
        
        assert len(detections) == 0
    
    def test_detect_objects_with_detections(self, detector, mock_yolo_model):
        """Testa detecção com objetos encontrados."""
        # Mock de detecção
        mock_box = Mock()
        mock_box.conf = [0.8]
        mock_box.cls = [0]  # person
        mock_box.xyxy = [[100, 100, 200, 200]]
        
        mock_boxes = Mock()
        mock_boxes.__iter__ = Mock(return_value=iter([mock_box]))
        
        mock_result = Mock()
        mock_result.boxes = mock_boxes
        
        mock_yolo_model.return_value = [mock_result]
        
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        detections = detector.detect_objects(frame)
        
        assert len(detections) == 1
        assert detections[0].name == "pessoa"
        assert detections[0].confidence == 0.8
        assert detections[0].bbox == (100, 100, 200, 200)
    
    def test_detect_objects_low_confidence_filtered(self, detector, mock_yolo_model):
        """Testa filtragem de detecções com baixa confiança."""
        # Mock de detecção com baixa confiança
        mock_box = Mock()
        mock_box.conf = [0.3]  # Abaixo do threshold (0.5)
        mock_box.cls = [0]
        mock_box.xyxy = [[100, 100, 200, 200]]
        
        mock_boxes = Mock()
        mock_boxes.__iter__ = Mock(return_value=iter([mock_box]))
        
        mock_result = Mock()
        mock_result.boxes = mock_boxes
        
        mock_yolo_model.return_value = [mock_result]
        
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        detections = detector.detect_objects(frame)
        
        assert len(detections) == 0
    
    def test_detect_objects_unknown_class_filtered(self, detector, mock_yolo_model):
        """Testa filtragem de classes não mapeadas."""
        # Mock de detecção com classe não mapeada
        mock_box = Mock()
        mock_box.conf = [0.8]
        mock_box.cls = [99]  # Classe não existe no mapeamento
        mock_box.xyxy = [[100, 100, 200, 200]]
        
        mock_boxes = Mock()
        mock_boxes.__iter__ = Mock(return_value=iter([mock_box]))
        
        mock_result = Mock()
        mock_result.boxes = mock_boxes
        
        # Adicionar classe não mapeada ao modelo
        mock_yolo_model.names[99] = 'unknown_object'
        mock_yolo_model.return_value = [mock_result]
        
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        detections = detector.detect_objects(frame)
        
        assert len(detections) == 0
    
    def test_detect_objects_sorting_by_area(self, detector, mock_yolo_model):
        """Testa ordenação das detecções por área (proximidade)."""
        # Mock de duas detecções com áreas diferentes
        mock_box1 = Mock()
        mock_box1.conf = [0.8]
        mock_box1.cls = [0]  # person
        mock_box1.xyxy = [[100, 100, 150, 150]]  # Área menor
        
        mock_box2 = Mock()
        mock_box2.conf = [0.7]
        mock_box2.cls = [1]  # car
        mock_box2.xyxy = [[200, 200, 300, 300]]  # Área maior
        
        mock_boxes = Mock()
        mock_boxes.__iter__ = Mock(return_value=iter([mock_box1, mock_box2]))
        
        mock_result = Mock()
        mock_result.boxes = mock_boxes
        
        mock_yolo_model.return_value = [mock_result]
        
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        detections = detector.detect_objects(frame)
        
        assert len(detections) == 2
        # Primeiro deve ser o carro (área maior)
        assert detections[0].name == "carro"
        assert detections[1].name == "pessoa"
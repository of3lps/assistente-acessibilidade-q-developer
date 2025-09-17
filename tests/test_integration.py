"""
Testes de integração para o sistema completo.
"""

import pytest
import numpy as np
from unittest.mock import Mock, patch, MagicMock
import sys
import os
import cv2

# Adicionar src ao path para importar módulos
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from assistente_acessibilidade import AccessibilityAssistant, Detection

class TestAccessibilityAssistantIntegration:
    """Testes de integração para o sistema completo."""
    
    @pytest.fixture
    def mock_camera(self):
        """Mock da câmera."""
        with patch('cv2.VideoCapture') as mock_cap:
            mock_camera = Mock()
            mock_camera.isOpened.return_value = True
            mock_camera.read.return_value = (True, np.zeros((480, 640, 3), dtype=np.uint8))
            mock_cap.return_value = mock_camera
            yield mock_camera
    
    @pytest.fixture
    def mock_yolo(self):
        """Mock do YOLO."""
        with patch('assistente_acessibilidade.YOLO') as mock_yolo_class:
            mock_model = Mock()
            mock_model.names = {0: 'person', 1: 'car'}
            
            # Mock resultado vazio por padrão
            mock_result = Mock()
            mock_result.boxes = None
            mock_model.return_value = [mock_result]
            
            mock_yolo_class.return_value = mock_model
            yield mock_model
    
    @pytest.fixture
    def mock_tts(self):
        """Mock do TTS."""
        with patch('assistente_acessibilidade.pyttsx3') as mock_pyttsx3:
            mock_engine = Mock()
            mock_engine.getProperty.return_value = []
            mock_pyttsx3.init.return_value = mock_engine
            yield mock_engine
    
    @pytest.fixture
    def mock_cv2_display(self):
        """Mock das funções de display do OpenCV."""
        with patch('cv2.imshow') as mock_imshow, \
             patch('cv2.waitKey') as mock_waitkey, \
             patch('cv2.destroyAllWindows') as mock_destroy:
            
            # Simular pressionar 'q' na segunda iteração
            mock_waitkey.side_effect = [ord('x'), ord('q')]
            yield mock_imshow, mock_waitkey, mock_destroy
    
    def test_assistant_initialization(self, mock_camera, mock_yolo, mock_tts):
        """Testa inicialização completa do assistente."""
        assistant = AccessibilityAssistant(camera_id=0, model_path='test.pt')
        
        assert assistant.camera_id == 0
        assert assistant.detector is not None
        assert assistant.voice_assistant is not None
        assert assistant.visual_interface is not None
        assert not assistant.running
    
    def test_run_camera_not_available(self, mock_yolo, mock_tts):
        """Testa comportamento quando câmera não está disponível."""
        with patch('cv2.VideoCapture') as mock_cap:
            mock_camera = Mock()
            mock_camera.isOpened.return_value = False
            mock_cap.return_value = mock_camera
            
            assistant = AccessibilityAssistant()
            assistant.run()  # Deve retornar sem erro
            
            mock_camera.release.assert_not_called()
    
    def test_run_normal_execution(self, mock_camera, mock_yolo, mock_tts, mock_cv2_display):
        """Testa execução normal do assistente."""
        mock_imshow, mock_waitkey, mock_destroy = mock_cv2_display
        
        assistant = AccessibilityAssistant()
        assistant.run()
        
        # Verificar se a câmera foi configurada
        mock_camera.set.assert_any_call(cv2.CAP_PROP_FRAME_WIDTH, 640)
        mock_camera.set.assert_any_call(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        # Verificar se frames foram lidos
        assert mock_camera.read.call_count >= 2
        
        # Verificar se display foi chamado
        assert mock_imshow.call_count >= 2
        
        # Verificar limpeza
        mock_camera.release.assert_called_once()
        mock_destroy.assert_called_once()
    
    def test_run_with_detections_and_announcements(self, mock_camera, mock_yolo, mock_tts, mock_cv2_display):
        """Testa execução com detecções e anúncios."""
        mock_imshow, mock_waitkey, mock_destroy = mock_cv2_display
        
        # Configurar detecção mock
        mock_box = Mock()
        mock_box.conf = [0.8]
        mock_box.cls = [0]  # person
        mock_box.xyxy = [[100, 100, 300, 300]]  # Objeto grande (próximo)
        
        mock_boxes = Mock()
        mock_boxes.__iter__ = Mock(return_value=iter([mock_box]))
        
        mock_result = Mock()
        mock_result.boxes = mock_boxes
        
        mock_yolo.return_value = [mock_result]
        
        with patch('threading.Thread') as mock_thread:
            assistant = AccessibilityAssistant()
            assistant.run()
            
            # Verificar se thread de voz foi criada
            mock_thread.assert_called()
    
    def test_run_keyboard_interrupt(self, mock_camera, mock_yolo, mock_tts):
        """Testa interrupção por teclado."""
        mock_camera.read.side_effect = KeyboardInterrupt()
        
        with patch('cv2.imshow'), patch('cv2.waitKey'), patch('cv2.destroyAllWindows'):
            assistant = AccessibilityAssistant()
            assistant.run()  # Deve encerrar graciosamente
            
            mock_camera.release.assert_called_once()
    
    def test_run_camera_read_failure(self, mock_camera, mock_yolo, mock_tts, mock_cv2_display):
        """Testa falha na leitura da câmera."""
        mock_imshow, mock_waitkey, mock_destroy = mock_cv2_display
        
        # Simular falha na leitura após alguns frames
        mock_camera.read.side_effect = [(True, np.zeros((480, 640, 3))), (False, None)]
        
        assistant = AccessibilityAssistant()
        assistant.run()
        
        # Deve encerrar graciosamente
        mock_camera.release.assert_called_once()
        mock_destroy.assert_called_once()
    
    def test_stop_method(self, mock_camera, mock_yolo, mock_tts):
        """Testa método stop."""
        assistant = AccessibilityAssistant()
        assistant.running = True
        
        assistant.stop()
        
        assert not assistant.running
    
    def test_voice_toggle_functionality(self, mock_camera, mock_yolo, mock_tts, mock_cv2_display):
        """Testa funcionalidade de alternar voz."""
        mock_imshow, mock_waitkey, mock_destroy = mock_cv2_display
        
        # Simular pressionar 's' para silenciar, depois 'q' para sair
        mock_waitkey.side_effect = [ord('s'), ord('q')]
        
        assistant = AccessibilityAssistant()
        original_cooldown = assistant.voice_assistant.cooldown
        
        assistant.run()
        
        # Cooldown deve ter sido alterado
        assert assistant.voice_assistant.cooldown != original_cooldown
    
    def test_frame_processing_optimization(self, mock_camera, mock_yolo, mock_tts, mock_cv2_display):
        """Testa otimização de processamento de frames."""
        mock_imshow, mock_waitkey, mock_destroy = mock_cv2_display
        
        # Configurar múltiplos frames
        frames = [np.zeros((480, 640, 3), dtype=np.uint8) for _ in range(10)]
        mock_camera.read.side_effect = [(True, frame) for frame in frames] + [(False, None)]
        
        assistant = AccessibilityAssistant()
        assistant.run()
        
        # YOLO deve ser chamado apenas a cada 5 frames
        # Com 10 frames, deve ser chamado 2 vezes (frames 0 e 5)
        assert mock_yolo.call_count == 2
    
    def test_detection_announcement_priority(self, mock_camera, mock_yolo, mock_tts, mock_cv2_display):
        """Testa priorização de anúncios por proximidade."""
        mock_imshow, mock_waitkey, mock_destroy = mock_cv2_display
        
        # Configurar duas detecções: uma distante e uma próxima
        mock_box1 = Mock()  # Objeto distante
        mock_box1.conf = [0.7]
        mock_box1.cls = [0]  # person
        mock_box1.xyxy = [[100, 100, 120, 120]]  # Pequeno
        
        mock_box2 = Mock()  # Objeto próximo
        mock_box2.conf = [0.8]
        mock_box2.cls = [1]  # car
        mock_box2.xyxy = [[200, 200, 400, 400]]  # Grande
        
        mock_boxes = Mock()
        mock_boxes.__iter__ = Mock(return_value=iter([mock_box1, mock_box2]))
        
        mock_result = Mock()
        mock_result.boxes = mock_boxes
        
        mock_yolo.return_value = [mock_result]
        
        with patch('threading.Thread') as mock_thread:
            assistant = AccessibilityAssistant()
            assistant.run()
            
            # Deve anunciar apenas o objeto mais próximo (carro)
            mock_thread.assert_called()
            # Verificar se foi chamado com a mensagem do carro
            call_args = mock_thread.call_args[1]['args'][0]
            assert 'carro' in call_args
    
    def test_visual_interface_integration(self, mock_camera, mock_yolo, mock_tts, mock_cv2_display):
        """Testa integração da interface visual."""
        mock_imshow, mock_waitkey, mock_destroy = mock_cv2_display
        
        # Configurar detecção
        mock_box = Mock()
        mock_box.conf = [0.8]
        mock_box.cls = [0]  # person
        mock_box.xyxy = [[100, 100, 200, 200]]
        
        mock_boxes = Mock()
        mock_boxes.__iter__ = Mock(return_value=iter([mock_box]))
        
        mock_result = Mock()
        mock_result.boxes = mock_boxes
        
        mock_yolo.return_value = [mock_result]
        
        assistant = AccessibilityAssistant()
        assistant.run()
        
        # Verificar se imshow foi chamado com frames processados
        assert mock_imshow.call_count >= 2
        
        # Verificar se o título da janela está correto
        call_args = mock_imshow.call_args_list[0][0]
        assert 'Assistente de Acessibilidade Visual' in call_args[0]
"""
Testes unitários para o sistema de síntese de voz.
"""

import pytest
import time
from unittest.mock import Mock, patch, MagicMock
import sys
import os

# Adicionar src ao path para importar módulos
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from assistente_acessibilidade import VoiceAssistant

class TestVoiceAssistant:
    """Testes para a classe VoiceAssistant."""
    
    @pytest.fixture
    def mock_tts(self):
        """Mock do sistema TTS."""
        with patch('assistente_acessibilidade.pyttsx3') as mock_pyttsx3:
            mock_engine = Mock()
            mock_engine.getProperty.return_value = []  # Sem vozes disponíveis
            mock_pyttsx3.init.return_value = mock_engine
            yield mock_engine
    
    @pytest.fixture
    def voice_assistant(self, mock_tts):
        """Instância do assistente de voz para testes."""
        return VoiceAssistant(rate=150, cooldown=1.0)
    
    def test_init_default_values(self, mock_tts):
        """Testa inicialização com valores padrão."""
        assistant = VoiceAssistant()
        assert assistant.cooldown == 2.0
        assert not assistant.speaking
        assert assistant.last_announcement == 0
        mock_tts.setProperty.assert_called_with('rate', 150)
    
    def test_init_custom_values(self, mock_tts):
        """Testa inicialização com valores customizados."""
        assistant = VoiceAssistant(rate=200, cooldown=3.0)
        assert assistant.cooldown == 3.0
        mock_tts.setProperty.assert_called_with('rate', 200)
    
    def test_init_portuguese_voice_selection(self, mock_tts):
        """Testa seleção de voz em português."""
        # Mock de vozes disponíveis
        mock_voice1 = Mock()
        mock_voice1.name = "English Voice"
        mock_voice1.id = "en_voice"
        
        mock_voice2 = Mock()
        mock_voice2.name = "Portuguese Brasil Voice"
        mock_voice2.id = "pt_br_voice"
        
        mock_tts.getProperty.return_value = [mock_voice1, mock_voice2]
        
        VoiceAssistant()
        
        # Verificar se a voz portuguesa foi selecionada
        mock_tts.setProperty.assert_any_call('voice', 'pt_br_voice')
    
    def test_speak_first_call(self, voice_assistant, mock_tts):
        """Testa primeira chamada do speak (deve funcionar)."""
        with patch('threading.Thread') as mock_thread:
            voice_assistant.speak("teste")
            mock_thread.assert_called_once()
    
    def test_speak_cooldown_active(self, voice_assistant, mock_tts):
        """Testa speak durante cooldown (não deve funcionar)."""
        # Simular que já falou recentemente
        voice_assistant.last_announcement = time.time()
        
        with patch('threading.Thread') as mock_thread:
            voice_assistant.speak("teste")
            mock_thread.assert_not_called()
    
    def test_speak_while_speaking(self, voice_assistant, mock_tts):
        """Testa speak enquanto já está falando (não deve funcionar)."""
        voice_assistant.speaking = True
        
        with patch('threading.Thread') as mock_thread:
            voice_assistant.speak("teste")
            mock_thread.assert_not_called()
    
    def test_do_speak_success(self, voice_assistant, mock_tts):
        """Testa execução bem-sucedida da síntese de voz."""
        voice_assistant._do_speak("teste")
        
        mock_tts.say.assert_called_once_with("teste")
        mock_tts.runAndWait.assert_called_once()
        assert not voice_assistant.speaking
    
    def test_do_speak_exception_handling(self, voice_assistant, mock_tts):
        """Testa tratamento de exceções na síntese de voz."""
        mock_tts.say.side_effect = Exception("TTS Error")
        
        voice_assistant._do_speak("teste")
        
        # Deve resetar o estado mesmo com erro
        assert not voice_assistant.speaking
    
    def test_speak_cooldown_timing(self, voice_assistant, mock_tts):
        """Testa timing do cooldown."""
        # Primeira chamada deve funcionar
        with patch('threading.Thread') as mock_thread:
            voice_assistant.speak("primeiro")
            assert mock_thread.call_count == 1
        
        # Segunda chamada imediata não deve funcionar
        with patch('threading.Thread') as mock_thread:
            voice_assistant.speak("segundo")
            mock_thread.assert_not_called()
        
        # Simular passagem do tempo
        voice_assistant.last_announcement = time.time() - 2.0
        
        # Terceira chamada após cooldown deve funcionar
        with patch('threading.Thread') as mock_thread:
            voice_assistant.speak("terceiro")
            mock_thread.assert_called_once()
    
    @patch('time.time')
    def test_speak_exact_cooldown_boundary(self, mock_time, voice_assistant, mock_tts):
        """Testa comportamento no limite exato do cooldown."""
        # Configurar tempo mock
        mock_time.side_effect = [100.0, 101.0, 102.0]  # Exatamente no limite
        
        with patch('threading.Thread') as mock_thread:
            voice_assistant.speak("teste1")
            assert mock_thread.call_count == 1
            
            # Atualizar last_announcement
            voice_assistant.last_announcement = 100.0
            
            # No limite exato (diferença = 1.0, cooldown = 1.0)
            voice_assistant.speak("teste2")
            mock_thread.assert_called_once()  # Não deve chamar novamente
    
    def test_multiple_threads_safety(self, voice_assistant, mock_tts):
        """Testa segurança com múltiplas threads."""
        import threading
        
        results = []
        
        def call_speak(text):
            with patch('threading.Thread') as mock_thread:
                voice_assistant.speak(text)
                results.append(mock_thread.called)
        
        # Simular múltiplas chamadas simultâneas
        threads = []
        for i in range(5):
            t = threading.Thread(target=call_speak, args=(f"teste{i}",))
            threads.append(t)
        
        for t in threads:
            t.start()
        
        for t in threads:
            t.join()
        
        # Apenas uma deve ter passado pelo cooldown
        assert sum(results) <= 1
import { useState, useEffect, useRef } from 'react';
import { Send, Mic, MicOff, Loader, Volume2, VolumeX } from 'lucide-react';
import { useProject } from '../../contexts/ProjectContext';
import { useVoiceInput } from '../../hooks/useVoiceInput';
import { useAudioPlayback } from '../../hooks/useAudioPlayback';
import { projectsApi } from '../../services/api';
import WorldBuildingChat from './WorldBuildingChat';
import DraftingChat from './DraftingChat';

const RightPanel = () => {
  const { currentProject, refreshProject } = useProject();
  const [message, setMessage] = useState('');
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);
  
  const {
    isListening,
    transcript,
    isSupported: voiceSupported,
    startListening,
    stopListening,
    resetTranscript,
  } = useVoiceInput();

  const {
    isPlaying,
    playAudio,
    stopAudio,
  } = useAudioPlayback();

  useEffect(() => {
    if (transcript) {
      setMessage(transcript);
    }
  }, [transcript]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleVoiceToggle = () => {
    if (isListening) {
      stopListening();
    } else {
      resetTranscript();
      startListening();
    }
  };

  const addMessage = (role, content, audio = null) => {
    setMessages((prev) => [...prev, { role, content, audio, timestamp: new Date() }]);
    
    // Auto-play audio for assistant messages if available
    if (role === 'assistant' && audio && currentProject?.tts_enabled) {
      playAudio(audio);
    }
  };

  const handleToggleTTS = async () => {
    if (!currentProject) return;
    
    try {
      await projectsApi.toggleTTS(currentProject.id);
      await refreshProject();
    } catch (error) {
      console.error('Failed to toggle TTS:', error);
    }
  };

  if (!currentProject) {
    return (
      <div className="w-96 bg-gray-50 border-l border-gray-200 flex items-center justify-center">
        <p className="text-gray-500 text-sm">No project selected</p>
      </div>
    );
  }

  return (
    <div className="w-96 bg-gray-50 border-l border-gray-200 flex flex-col h-full">
      <div className="border-b border-gray-200 p-4">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-lg font-semibold text-gray-800">AI Assistant</h2>
            <p className="text-sm text-gray-500 mt-1">
              {currentProject.phase === 'worldbuilding' ? 'World Building' : 'Chapter Drafting'}
            </p>
          </div>
          <button
            onClick={handleToggleTTS}
            className={`p-2 rounded-md transition-colors ${
              currentProject?.tts_enabled
                ? 'bg-blue-100 text-blue-600 hover:bg-blue-200'
                : 'bg-gray-100 text-gray-400 hover:bg-gray-200'
            }`}
            title={currentProject?.tts_enabled ? 'TTS Enabled' : 'TTS Disabled'}
          >
            {currentProject?.tts_enabled ? <Volume2 size={20} /> : <VolumeX size={20} />}
          </button>
        </div>
      </div>

      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {currentProject.phase === 'worldbuilding' ? (
          <WorldBuildingChat messages={messages} addMessage={addMessage} />
        ) : (
          <DraftingChat messages={messages} addMessage={addMessage} />
        )}
        
        {messages.map((msg, idx) => (
          <div
            key={idx}
            className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            <div
              className={`max-w-[80%] rounded-lg p-3 ${
                msg.role === 'user'
                  ? 'bg-blue-600 text-white'
                  : 'bg-white text-gray-800 shadow-sm'
              }`}
            >
              <p className="text-sm whitespace-pre-wrap">{msg.content}</p>
              <div className="flex items-center justify-between mt-1">
                <span className="text-xs opacity-70">
                  {msg.timestamp.toLocaleTimeString()}
                </span>
                {msg.audio && msg.role === 'assistant' && (
                  <button
                    onClick={() => playAudio(msg.audio)}
                    className="text-xs opacity-70 hover:opacity-100 ml-2"
                    title="Play audio"
                  >
                    <Volume2 size={14} />
                  </button>
                )}
              </div>
            </div>
          </div>
        ))}
        
        {loading && (
          <div className="flex justify-start">
            <div className="bg-white rounded-lg p-3 shadow-sm">
              <Loader className="animate-spin" size={20} />
            </div>
          </div>
        )}
        
        <div ref={messagesEndRef} />
      </div>

      <div className="border-t border-gray-200 p-4">
        <div className="flex gap-2">
          <textarea
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            onKeyDown={(e) => {
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                // Handle send
              }
            }}
            placeholder="Type your message..."
            className="flex-1 px-3 py-2 border border-gray-300 rounded-md resize-none focus:outline-none focus:ring-2 focus:ring-blue-500"
            rows={3}
          />
          <div className="flex flex-col gap-2">
            {voiceSupported && (
              <button
                onClick={handleVoiceToggle}
                className={`p-2 rounded-md transition-colors ${
                  isListening
                    ? 'bg-red-600 text-white hover:bg-red-700'
                    : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
                }`}
                title={isListening ? 'Stop recording' : 'Start voice input'}
              >
                {isListening ? <MicOff size={20} /> : <Mic size={20} />}
              </button>
            )}
            <button
              onClick={() => {
                if (message.trim()) {
                  addMessage('user', message);
                  setMessage('');
                  resetTranscript();
                }
              }}
              disabled={!message.trim() || loading}
              className="p-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
              title="Send message"
            >
              <Send size={20} />
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default RightPanel;

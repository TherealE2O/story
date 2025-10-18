import { useState, useEffect } from 'react';
import { useProject } from '../../contexts/ProjectContext';
import { worldbuildingApi } from '../../services/api';
import { X, SkipForward } from 'lucide-react';

const WorldBuildingChat = ({ messages, addMessage }) => {
  const { currentProject, refreshProject } = useProject();
  const [currentQuestion, setCurrentQuestion] = useState(null);
  const [pendingQuestions, setPendingQuestions] = useState([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (currentProject?.questions) {
      const pending = currentProject.questions.filter(q => q.status === 'pending');
      setPendingQuestions(pending);
      if (!currentQuestion && pending.length > 0) {
        setCurrentQuestion(pending[0]);
        addMessage('assistant', pending[0].text);
      }
    }
  }, [currentProject]);

  const handleAnswer = async (answerText) => {
    if (!currentQuestion || !answerText.trim()) return;

    setLoading(true);
    try {
      const response = await worldbuildingApi.submitAnswer(
        currentProject.id,
        currentQuestion.id,
        answerText
      );

      addMessage('user', answerText);

      // Add AI response with audio
      const aiResponse = response.data;
      addMessage('assistant', aiResponse.text, aiResponse.audio);

      await refreshProject();
      
      // Move to next question
      const nextPending = pendingQuestions.filter(q => q.id !== currentQuestion.id);
      if (nextPending.length > 0) {
        setCurrentQuestion(nextPending[0]);
      } else {
        setCurrentQuestion(null);
      }
    } catch (error) {
      console.error('Failed to submit answer:', error);
      addMessage('assistant', 'Sorry, there was an error processing your answer.');
    } finally {
      setLoading(false);
    }
  };

  const handleSkip = async () => {
    if (!currentQuestion) return;

    setLoading(true);
    try {
      await worldbuildingApi.skipQuestion(currentProject.id, currentQuestion.id);
      addMessage('assistant', 'Question skipped.');
      
      await refreshProject();
      
      const nextPending = pendingQuestions.filter(q => q.id !== currentQuestion.id);
      if (nextPending.length > 0) {
        setCurrentQuestion(nextPending[0]);
        addMessage('assistant', nextPending[0].text);
      } else {
        setCurrentQuestion(null);
      }
    } catch (error) {
      console.error('Failed to skip question:', error);
    } finally {
      setLoading(false);
    }
  };

  const handlePrune = async (entityName) => {
    setLoading(true);
    try {
      await worldbuildingApi.pruneEntity(currentProject.id, entityName);
      addMessage('assistant', `Pruned all questions about "${entityName}".`);
      await refreshProject();
    } catch (error) {
      console.error('Failed to prune entity:', error);
    } finally {
      setLoading(false);
    }
  };

  const generateSourceOfTruth = async () => {
    setLoading(true);
    try {
      addMessage('assistant', 'Generating your Source of Truth document...');
      await worldbuildingApi.generateSourceOfTruth(currentProject.id);
      await refreshProject();
      
      const successMessage = 'Source of Truth generated! You can now view it in the left panel and start drafting chapters.';
      addMessage('assistant', successMessage);
    } catch (error) {
      console.error('Failed to generate source of truth:', error);
      addMessage('assistant', 'Sorry, there was an error generating the document.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-4">
      {currentQuestion && (
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-3">
          <div className="flex items-start justify-between mb-2">
            <p className="text-sm font-medium text-blue-900">Current Question</p>
            <button
              onClick={handleSkip}
              disabled={loading}
              className="text-blue-600 hover:text-blue-800"
              title="Skip this question"
            >
              <SkipForward size={16} />
            </button>
          </div>
          {currentQuestion.entity_name && (
            <div className="flex items-center gap-2 mb-2">
              <span className="text-xs bg-blue-200 text-blue-800 px-2 py-1 rounded">
                {currentQuestion.entity_type}: {currentQuestion.entity_name}
              </span>
              <button
                onClick={() => handlePrune(currentQuestion.entity_name)}
                disabled={loading}
                className="text-xs text-red-600 hover:text-red-800"
                title="Mark as unimportant and skip all related questions"
              >
                <X size={14} />
              </button>
            </div>
          )}
          <p className="text-sm text-gray-600">
            {pendingQuestions.length} questions remaining
          </p>
        </div>
      )}

      {!currentQuestion && currentProject?.questions?.length > 0 && !currentProject.source_of_truth && (
        <button
          onClick={generateSourceOfTruth}
          disabled={loading}
          className="w-full py-2 bg-green-600 text-white rounded-md hover:bg-green-700 disabled:opacity-50"
        >
          Generate Source of Truth
        </button>
      )}
    </div>
  );
};

export default WorldBuildingChat;

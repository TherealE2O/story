import { useState } from 'react';
import { useProject } from '../../contexts/ProjectContext';
import { draftingApi } from '../../services/api';

const DraftingChat = ({ messages, addMessage }) => {
  const { currentProject, refreshProject } = useProject();
  const [loading, setLoading] = useState(false);

  const parseCommand = (text) => {
    const lowerText = text.toLowerCase().trim();
    
    if (lowerText.endsWith('exact.')) {
      return {
        content: text.slice(0, -6).trim(),
        command: 'exact'
      };
    } else if (lowerText.endsWith('improve.')) {
      return {
        content: text.slice(0, -8).trim(),
        command: 'improve'
      };
    }
    
    return {
      content: text,
      command: 'improve'
    };
  };

  const handleRefinement = async (text, chapterNumber) => {
    setLoading(true);
    try {
      const { content, command } = parseCommand(text);
      
      const response = await draftingApi.refineChapter(
        currentProject.id,
        chapterNumber,
        { content, command }
      );

      // Handle AI response with audio
      const aiResponse = response.data;
      addMessage('assistant', aiResponse.text, aiResponse.audio);

      if (!aiResponse.needs_clarification) {
        await refreshProject();
      }
    } catch (error) {
      console.error('Failed to refine:', error);
      addMessage('assistant', 'Sorry, there was an error refining the text.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-4">
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-3">
        <p className="text-sm font-medium text-blue-900 mb-2">Commands</p>
        <ul className="text-xs text-gray-700 space-y-1">
          <li><code className="bg-white px-1 rounded">...exact.</code> - Use text exactly as written</li>
          <li><code className="bg-white px-1 rounded">...improve.</code> - Enhance and polish the text</li>
        </ul>
      </div>
    </div>
  );
};

export default DraftingChat;

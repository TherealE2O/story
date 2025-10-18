import { useState, useEffect } from 'react';
import { useProject } from '../../contexts/ProjectContext';
import { draftingApi } from '../../services/api';
import { Save, FileText } from 'lucide-react';

const CenterPanel = () => {
  const { currentProject } = useProject();
  const [chapters, setChapters] = useState([]);
  const [selectedChapter, setSelectedChapter] = useState(null);
  const [content, setContent] = useState('');
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (currentProject?.id && currentProject.phase === 'drafting') {
      loadChapters();
    }
  }, [currentProject]);

  const loadChapters = async () => {
    try {
      const response = await draftingApi.listChapters(currentProject.id);
      setChapters(response.data);
      if (response.data.length > 0 && !selectedChapter) {
        selectChapter(response.data[0]);
      }
    } catch (error) {
      console.error('Failed to load chapters:', error);
    }
  };

  const selectChapter = async (chapter) => {
    setSelectedChapter(chapter);
    setContent(chapter.draft_text);
  };

  const handleContentChange = (e) => {
    setContent(e.target.value);
  };

  const saveChapter = async () => {
    if (!selectedChapter) return;
    
    setLoading(true);
    try {
      // In a real implementation, this would update the chapter
      console.log('Saving chapter:', selectedChapter.chapter_number);
      // Update local state
      const updatedChapter = { ...selectedChapter, draft_text: content };
      setSelectedChapter(updatedChapter);
    } catch (error) {
      console.error('Failed to save chapter:', error);
    } finally {
      setLoading(false);
    }
  };

  if (!currentProject) {
    return (
      <div className="flex-1 flex items-center justify-center bg-white">
        <div className="text-center text-gray-500">
          <FileText size={48} className="mx-auto mb-4 text-gray-300" />
          <p>Create or select a project to begin</p>
        </div>
      </div>
    );
  }

  if (currentProject.phase === 'worldbuilding') {
    return (
      <div className="flex-1 flex items-center justify-center bg-white">
        <div className="text-center text-gray-500">
          <FileText size={48} className="mx-auto mb-4 text-gray-300" />
          <p>Complete worldbuilding to start drafting</p>
        </div>
      </div>
    );
  }

  return (
    <div className="flex-1 flex flex-col bg-white">
      <div className="border-b border-gray-200 p-4 flex items-center justify-between">
        <div className="flex items-center gap-4">
          <h2 className="text-lg font-semibold text-gray-800">
            {selectedChapter ? `Chapter ${selectedChapter.chapter_number}` : 'Novel Draft'}
          </h2>
          {chapters.length > 0 && (
            <select
              value={selectedChapter?.chapter_number || ''}
              onChange={(e) => {
                const chapter = chapters.find(ch => ch.chapter_number === parseInt(e.target.value));
                if (chapter) selectChapter(chapter);
              }}
              className="px-3 py-1 border border-gray-300 rounded-md text-sm"
            >
              {chapters.map((ch) => (
                <option key={ch.chapter_number} value={ch.chapter_number}>
                  Chapter {ch.chapter_number}
                </option>
              ))}
            </select>
          )}
        </div>
        <button
          onClick={saveChapter}
          disabled={loading || !selectedChapter}
          className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          <Save size={16} />
          Save
        </button>
      </div>

      <div className="flex-1 overflow-y-auto p-8">
        {selectedChapter ? (
          <textarea
            value={content}
            onChange={handleContentChange}
            className="w-full h-full min-h-[600px] p-4 border-none outline-none resize-none font-serif text-lg leading-relaxed"
            placeholder="Your novel text will appear here..."
          />
        ) : (
          <div className="flex items-center justify-center h-full text-gray-400">
            <p>No chapter selected</p>
          </div>
        )}
      </div>

      {selectedChapter && (
        <div className="border-t border-gray-200 p-4 bg-gray-50">
          <div className="text-sm text-gray-600">
            <span className="font-medium">Word count:</span> {content.split(/\s+/).filter(Boolean).length}
          </div>
        </div>
      )}
    </div>
  );
};

export default CenterPanel;

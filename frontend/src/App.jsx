import { useState } from 'react';
import { ProjectProvider, useProject } from './contexts/ProjectContext';
import LeftPanel from './components/LeftPanel/LeftPanel';
import CenterPanel from './components/CenterPanel/CenterPanel';
import RightPanel from './components/RightPanel/RightPanel';
import { Plus, FolderOpen } from 'lucide-react';

const AppContent = () => {
  const { currentProject, projects, createProject, loadProject } = useProject();
  const [showProjectList, setShowProjectList] = useState(false);

  const handleNewProject = async () => {
    try {
      await createProject();
      setShowProjectList(false);
    } catch (error) {
      console.error('Failed to create project:', error);
    }
  };

  const handleLoadProject = async (projectId) => {
    try {
      await loadProject(projectId);
      setShowProjectList(false);
    } catch (error) {
      console.error('Failed to load project:', error);
    }
  };

  return (
    <div className="h-screen flex flex-col">
      <header className="bg-gray-800 text-white p-4 flex items-center justify-between">
        <h1 className="text-xl font-bold">Novelist's Assistant</h1>
        <div className="flex gap-2">
          <button
            onClick={handleNewProject}
            className="flex items-center gap-2 px-4 py-2 bg-blue-600 rounded-md hover:bg-blue-700"
          >
            <Plus size={16} />
            New Project
          </button>
          <button
            onClick={() => setShowProjectList(!showProjectList)}
            className="flex items-center gap-2 px-4 py-2 bg-gray-700 rounded-md hover:bg-gray-600"
          >
            <FolderOpen size={16} />
            Projects
          </button>
        </div>
      </header>

      {showProjectList && (
        <div className="absolute top-16 right-4 bg-white shadow-lg rounded-lg p-4 w-80 max-h-96 overflow-y-auto z-50">
          <h2 className="font-semibold mb-3">Your Projects</h2>
          {projects.length === 0 ? (
            <p className="text-gray-500 text-sm">No projects yet</p>
          ) : (
            <div className="space-y-2">
              {projects.map((project) => (
                <button
                  key={project.id}
                  onClick={() => handleLoadProject(project.id)}
                  className={`w-full text-left p-3 rounded-md border transition-colors ${
                    currentProject?.id === project.id
                      ? 'border-blue-500 bg-blue-50'
                      : 'border-gray-200 hover:bg-gray-50'
                  }`}
                >
                  <div className="font-medium">
                    {project.title || `Project ${project.id.slice(0, 8)}`}
                  </div>
                  <div className="text-xs text-gray-500 mt-1">
                    Phase: {project.phase}
                  </div>
                </button>
              ))}
            </div>
          )}
        </div>
      )}

      <div className="flex-1 flex overflow-hidden">
        <LeftPanel />
        <CenterPanel />
        <RightPanel />
      </div>
    </div>
  );
};

function App() {
  return (
    <ProjectProvider>
      <AppContent />
    </ProjectProvider>
  );
}

export default App;

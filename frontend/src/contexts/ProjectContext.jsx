import { createContext, useContext, useState, useEffect } from 'react';
import { projectsApi } from '../services/api';

const ProjectContext = createContext();

export const useProject = () => {
  const context = useContext(ProjectContext);
  if (!context) {
    throw new Error('useProject must be used within ProjectProvider');
  }
  return context;
};

export const ProjectProvider = ({ children }) => {
  const [currentProject, setCurrentProject] = useState(null);
  const [projects, setProjects] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const loadProjects = async () => {
    try {
      setLoading(true);
      const response = await projectsApi.list();
      setProjects(response.data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const createProject = async () => {
    try {
      setLoading(true);
      const response = await projectsApi.create();
      setCurrentProject(response.data);
      await loadProjects();
      return response.data;
    } catch (err) {
      setError(err.message);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const loadProject = async (id) => {
    try {
      setLoading(true);
      const response = await projectsApi.get(id);
      setCurrentProject(response.data);
      return response.data;
    } catch (err) {
      setError(err.message);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const updateProject = async (id, data) => {
    try {
      setLoading(true);
      const response = await projectsApi.update(id, data);
      setCurrentProject(response.data);
      await loadProjects();
      return response.data;
    } catch (err) {
      setError(err.message);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const deleteProject = async (id) => {
    try {
      setLoading(true);
      await projectsApi.delete(id);
      if (currentProject?.id === id) {
        setCurrentProject(null);
      }
      await loadProjects();
    } catch (err) {
      setError(err.message);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadProjects();
  }, []);

  return (
    <ProjectContext.Provider
      value={{
        currentProject,
        projects,
        loading,
        error,
        createProject,
        loadProject,
        updateProject,
        deleteProject,
        refreshProject: () => currentProject && loadProject(currentProject.id),
      }}
    >
      {children}
    </ProjectContext.Provider>
  );
};

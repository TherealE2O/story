import { useState } from 'react';
import { Book, Users, MapPin, FileText } from 'lucide-react';
import { useProject } from '../../contexts/ProjectContext';

const LeftPanel = () => {
  const { currentProject } = useProject();
  const [activeTab, setActiveTab] = useState('plot');

  if (!currentProject?.source_of_truth) {
    return (
      <div className="w-80 bg-gray-50 border-r border-gray-200 p-4">
        <div className="text-gray-500 text-sm">
          Complete worldbuilding to view Source of Truth
        </div>
      </div>
    );
  }

  const { source_of_truth } = currentProject;

  const tabs = [
    { id: 'plot', label: 'Plot', icon: Book },
    { id: 'characters', label: 'Characters', icon: Users },
    { id: 'settings', label: 'Settings', icon: MapPin },
    { id: 'world', label: 'World Rules', icon: FileText },
  ];

  return (
    <div className="w-80 bg-gray-50 border-r border-gray-200 flex flex-col h-full">
      <div className="border-b border-gray-200 p-4">
        <h2 className="text-lg font-semibold text-gray-800">Source of Truth</h2>
      </div>

      <div className="flex border-b border-gray-200">
        {tabs.map((tab) => {
          const Icon = tab.icon;
          return (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`flex-1 flex items-center justify-center gap-2 py-3 text-sm font-medium transition-colors ${
                activeTab === tab.id
                  ? 'text-blue-600 border-b-2 border-blue-600 bg-white'
                  : 'text-gray-600 hover:text-gray-800 hover:bg-gray-100'
              }`}
            >
              <Icon size={16} />
              <span className="hidden lg:inline">{tab.label}</span>
            </button>
          );
        })}
      </div>

      <div className="flex-1 overflow-y-auto p-4">
        {activeTab === 'plot' && (
          <div className="space-y-4">
            <div>
              <h3 className="font-semibold text-gray-800 mb-2">Summary</h3>
              <p className="text-sm text-gray-600">{source_of_truth.plot_outline?.summary}</p>
            </div>
            {source_of_truth.plot_outline?.major_events?.length > 0 && (
              <div>
                <h3 className="font-semibold text-gray-800 mb-2">Major Events</h3>
                <ul className="space-y-2">
                  {source_of_truth.plot_outline.major_events.map((event, idx) => (
                    <li key={idx} className="text-sm text-gray-600 pl-4 border-l-2 border-blue-300">
                      {event}
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        )}

        {activeTab === 'characters' && (
          <div className="space-y-4">
            {Object.entries(source_of_truth.characters || {}).map(([name, char]) => (
              <div key={name} className="bg-white rounded-lg p-3 shadow-sm">
                <h3 className="font-semibold text-gray-800 mb-2">{name}</h3>
                {char.background && (
                  <p className="text-sm text-gray-600 mb-2">
                    <span className="font-medium">Background:</span> {char.background}
                  </p>
                )}
                {char.personality && (
                  <p className="text-sm text-gray-600 mb-2">
                    <span className="font-medium">Personality:</span> {char.personality}
                  </p>
                )}
                {char.motivations && (
                  <p className="text-sm text-gray-600">
                    <span className="font-medium">Motivations:</span> {char.motivations}
                  </p>
                )}
              </div>
            ))}
          </div>
        )}

        {activeTab === 'settings' && (
          <div className="space-y-4">
            {Object.entries(source_of_truth.settings || {}).map(([name, setting]) => (
              <div key={name} className="bg-white rounded-lg p-3 shadow-sm">
                <h3 className="font-semibold text-gray-800 mb-2">{name}</h3>
                {setting.description && (
                  <p className="text-sm text-gray-600 mb-2">{setting.description}</p>
                )}
                {setting.atmosphere && (
                  <p className="text-sm text-gray-600">
                    <span className="font-medium">Atmosphere:</span> {setting.atmosphere}
                  </p>
                )}
              </div>
            ))}
          </div>
        )}

        {activeTab === 'world' && (
          <div className="space-y-4">
            <div className="bg-white rounded-lg p-3 shadow-sm">
              <p className="text-sm text-gray-600">{source_of_truth.world_rules || 'No world rules defined'}</p>
            </div>
            {source_of_truth.themes?.length > 0 && (
              <div>
                <h3 className="font-semibold text-gray-800 mb-2">Themes</h3>
                <div className="flex flex-wrap gap-2">
                  {source_of_truth.themes.map((theme, idx) => (
                    <span
                      key={idx}
                      className="px-3 py-1 bg-blue-100 text-blue-700 rounded-full text-sm"
                    >
                      {theme}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export default LeftPanel;

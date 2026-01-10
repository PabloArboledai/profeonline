import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { IAgent, INotification } from '../types';
import { agentService, notificationService, AgentFilters } from '../services/agentService';

interface AgentsContextType {
  agents: IAgent[];
  notifications: INotification[];
  loading: boolean;
  error: string | null;
  filters: AgentFilters;
  setFilters: (filters: AgentFilters) => void;
  searchAgents: (filters: AgentFilters) => Promise<void>;
  getAgentById: (id: string) => IAgent | undefined;
  refreshAgents: () => Promise<void>;
  unreadCount: number;
}

const AgentsContext = createContext<AgentsContextType | undefined>(undefined);

interface AgentsProviderProps {
  children: ReactNode;
}

export const AgentsProvider: React.FC<AgentsProviderProps> = ({ children }) => {
  const [agents, setAgents] = useState<IAgent[]>([]);
  const [notifications, setNotifications] = useState<INotification[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [filters, setFilters] = useState<AgentFilters>({});

  const fetchAgents = async () => {
    try {
      setLoading(true);
      setError(null);
      const [agentsData, notificationsData] = await Promise.all([
        agentService.getAll(),
        notificationService.getAll(),
      ]);
      setAgents(agentsData);
      setNotifications(notificationsData);
    } catch (err) {
      setError('Error al cargar los agentes');
    } finally {
      setLoading(false);
    }
  };

  const searchAgents = async (searchFilters: AgentFilters) => {
    try {
      setLoading(true);
      setError(null);
      const data = await agentService.search(searchFilters);
      setAgents(data);
      setFilters(searchFilters);
    } catch (err) {
      setError('Error en la búsqueda');
    } finally {
      setLoading(false);
    }
  };

  const getAgentById = (id: string): IAgent | undefined => {
    return agents.find((agent) => agent.id === id);
  };

  const refreshAgents = async () => {
    await fetchAgents();
  };

  const unreadCount = notifications.filter((n) => !n.read).length;

  useEffect(() => {
    fetchAgents();
  }, []);

  return (
    <AgentsContext.Provider
      value={{
        agents,
        notifications,
        loading,
        error,
        filters,
        setFilters,
        searchAgents,
        getAgentById,
        refreshAgents,
        unreadCount,
      }}
    >
      {children}
    </AgentsContext.Provider>
  );
};

// eslint-disable-next-line react-refresh/only-export-components
export const useAgents = (): AgentsContextType => {
  const context = useContext(AgentsContext);
  if (context === undefined) {
    throw new Error('useAgents must be used within an AgentsProvider');
  }
  return context;
};

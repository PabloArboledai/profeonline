import { IAgent, INotification } from '../types';
import { mockAgents, mockNotifications } from './mockData';

export interface AgentFilters {
  status?: 'active' | 'inactive' | 'configuring';
  repository?: string;
  search?: string;
}

export const agentService = {
  getAll: async (): Promise<IAgent[]> => {
    // Simular delay de API
    await new Promise((resolve) => setTimeout(resolve, 300));
    return mockAgents;
  },

  getById: async (id: string): Promise<IAgent | undefined> => {
    await new Promise((resolve) => setTimeout(resolve, 200));
    return mockAgents.find((agent) => agent.id === id);
  },

  search: async (filters: AgentFilters): Promise<IAgent[]> => {
    await new Promise((resolve) => setTimeout(resolve, 300));

    let results = [...mockAgents];

    if (filters.search) {
      const searchLower = filters.search.toLowerCase();
      results = results.filter(
        (agent) =>
          agent.name.toLowerCase().includes(searchLower) ||
          agent.description.toLowerCase().includes(searchLower) ||
          agent.repository.toLowerCase().includes(searchLower)
      );
    }

    if (filters.status) {
      results = results.filter((agent) => agent.status === filters.status);
    }

    if (filters.repository) {
      results = results.filter((agent) =>
        agent.repository.toLowerCase().includes(filters.repository!.toLowerCase())
      );
    }

    return results;
  },

  getByStatus: async (status: IAgent['status']): Promise<IAgent[]> => {
    await new Promise((resolve) => setTimeout(resolve, 200));
    return mockAgents.filter((agent) => agent.status === status);
  },

  getActiveAgents: async (): Promise<IAgent[]> => {
    await new Promise((resolve) => setTimeout(resolve, 200));
    return mockAgents.filter((agent) => agent.status === 'active');
  },
};

export const notificationService = {
  getAll: async (): Promise<INotification[]> => {
    await new Promise((resolve) => setTimeout(resolve, 200));
    return mockNotifications;
  },

  getUnread: async (): Promise<INotification[]> => {
    await new Promise((resolve) => setTimeout(resolve, 200));
    return mockNotifications.filter((n) => !n.read);
  },

  getByAgent: async (agentId: string): Promise<INotification[]> => {
    await new Promise((resolve) => setTimeout(resolve, 200));
    return mockNotifications.filter((n) => n.agentId === agentId);
  },
};

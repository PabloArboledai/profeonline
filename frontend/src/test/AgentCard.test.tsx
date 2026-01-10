import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import { AgentCard } from '../components/AgentCard';
import { IAgent } from '../types';

const mockAgent: IAgent = {
  id: '1',
  name: 'PR Notifier',
  description: 'Notifica sobre nuevas Pull Requests',
  icon: '🔔',
  status: 'active',
  repository: 'PabloArboledai/profeonline',
  telegramChatId: '-1001234567890',
  events: ['pull_request', 'issue_comment'],
  commands: [
    {
      id: 'cmd1',
      name: 'List PRs',
      description: 'Lista PRs',
      trigger: '/prs',
      action: 'list_prs',
      enabled: true,
    },
  ],
  createdAt: '2024-01-15T10:00:00Z',
  lastActivity: '2024-01-20T15:30:00Z',
  messagesProcessed: 1247,
};

describe('AgentCard', () => {
  it('renders agent name', () => {
    render(
      <BrowserRouter>
        <AgentCard agent={mockAgent} />
      </BrowserRouter>
    );
    expect(screen.getByText('PR Notifier')).toBeInTheDocument();
  });

  it('renders agent repository', () => {
    render(
      <BrowserRouter>
        <AgentCard agent={mockAgent} />
      </BrowserRouter>
    );
    expect(screen.getByText('PabloArboledai/profeonline')).toBeInTheDocument();
  });

  it('renders agent status', () => {
    render(
      <BrowserRouter>
        <AgentCard agent={mockAgent} />
      </BrowserRouter>
    );
    expect(screen.getByText('Activo')).toBeInTheDocument();
  });

  it('renders agent events', () => {
    render(
      <BrowserRouter>
        <AgentCard agent={mockAgent} />
      </BrowserRouter>
    );
    expect(screen.getByText('pull_request')).toBeInTheDocument();
    expect(screen.getByText('issue_comment')).toBeInTheDocument();
  });

  it('renders messages processed count', () => {
    render(
      <BrowserRouter>
        <AgentCard agent={mockAgent} />
      </BrowserRouter>
    );
    expect(screen.getByText(/1,247 mensajes/)).toBeInTheDocument();
  });
});

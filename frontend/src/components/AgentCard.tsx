import React from 'react';
import { Link } from 'react-router-dom';
import { IAgent } from '../types';

interface AgentCardProps {
  agent: IAgent;
}

export const AgentCard: React.FC<AgentCardProps> = ({ agent }) => {
  const statusColors = {
    active: 'bg-green-100 text-green-700',
    inactive: 'bg-gray-100 text-gray-600',
    configuring: 'bg-yellow-100 text-yellow-700',
  };

  const statusLabels = {
    active: 'Activo',
    inactive: 'Inactivo',
    configuring: 'Configurando',
  };

  return (
    <Link to={`/agentes/${agent.id}`} className="block">
      <div className="card group cursor-pointer">
        <div className="flex items-start justify-between">
          <div className="flex items-center space-x-3">
            <div className="w-12 h-12 bg-primary-100 rounded-lg flex items-center justify-center text-2xl">
              {agent.icon}
            </div>
            <div>
              <h3 className="text-lg font-semibold text-gray-900 group-hover:text-primary-600 transition-colors">
                {agent.name}
              </h3>
              <p className="text-sm text-gray-500">{agent.repository}</p>
            </div>
          </div>
          <span
            className={`px-2 py-1 text-xs font-medium rounded-full ${statusColors[agent.status]}`}
          >
            {statusLabels[agent.status]}
          </span>
        </div>

        <p className="text-sm text-gray-600 mt-4 line-clamp-2">{agent.description}</p>

        {/* Events */}
        <div className="flex flex-wrap gap-1 mt-4">
          {agent.events.slice(0, 4).map((event) => (
            <span
              key={event}
              className="inline-block px-2 py-0.5 bg-primary-100 text-primary-700 text-xs rounded-full"
            >
              {event}
            </span>
          ))}
          {agent.events.length > 4 && (
            <span className="inline-block px-2 py-0.5 bg-gray-100 text-gray-600 text-xs rounded-full">
              +{agent.events.length - 4}
            </span>
          )}
        </div>

        {/* Footer */}
        <div className="flex items-center justify-between mt-4 pt-4 border-t border-gray-100">
          <div className="flex items-center space-x-4 text-sm text-gray-500">
            <span>📨 {agent.messagesProcessed.toLocaleString()} mensajes</span>
          </div>
          <div className="text-sm text-gray-500">
            {agent.commands.length} comandos
          </div>
        </div>
      </div>
    </Link>
  );
};

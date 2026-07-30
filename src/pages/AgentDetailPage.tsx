import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { IAgent } from '../types';
import { agentService } from '../services/agentService';
import { LoadingSpinner } from '../components';

export const AgentDetailPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const [agent, setAgent] = useState<IAgent | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchAgent = async () => {
      if (!id) return;
      setLoading(true);
      const data = await agentService.getById(id);
      setAgent(data || null);
      setLoading(false);
    };
    fetchAgent();
  }, [id]);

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

  if (loading) {
    return (
      <div className="container-custom py-12">
        <LoadingSpinner text="Cargando agente..." />
      </div>
    );
  }

  if (!agent) {
    return (
      <div className="container-custom py-12 text-center">
        <div className="text-5xl mb-4">🤖</div>
        <h1 className="text-2xl font-bold text-gray-900 mb-2">Agente no encontrado</h1>
        <p className="text-gray-600 mb-6">
          El agente que buscas no existe o ha sido eliminado.
        </p>
        <Link to="/agentes" className="btn btn-primary">
          Ver todos los agentes
        </Link>
      </div>
    );
  }

  return (
    <div className="bg-gray-50 min-h-screen">
      {/* Header con imagen de fondo */}
      <div className="bg-gradient-to-r from-primary-600 to-primary-800 h-48" />

      <div className="container-custom -mt-24 pb-12">
        <div className="grid lg:grid-cols-3 gap-8">
          {/* Profile Card */}
          <div className="lg:col-span-1">
            <div className="card text-center">
              <div className="w-20 h-20 bg-primary-100 rounded-xl flex items-center justify-center mx-auto text-4xl">
                {agent.icon}
              </div>
              <h1 className="text-2xl font-bold text-gray-900 mt-4">{agent.name}</h1>
              <p className="text-gray-500 mt-1">📁 {agent.repository}</p>

              {/* Status */}
              <div className="mt-4">
                <span
                  className={`px-3 py-1 text-sm font-medium rounded-full ${statusColors[agent.status]}`}
                >
                  {statusLabels[agent.status]}
                </span>
              </div>

              {/* Stats */}
              <div className="mt-4 p-4 bg-gray-50 rounded-lg">
                <span className="text-3xl font-bold text-primary-600">
                  {agent.messagesProcessed.toLocaleString()}
                </span>
                <span className="text-gray-500 block">mensajes procesados</span>
              </div>

              {/* CTA */}
              <button className="btn btn-primary w-full mt-4">
                {agent.status === 'active' ? 'Pausar Agente' : 'Activar Agente'}
              </button>
              <button className="btn btn-outline w-full mt-2">
                Editar Configuración
              </button>
            </div>

            {/* Telegram Info */}
            <div className="card mt-4">
              <h3 className="font-semibold text-gray-900 mb-3">Telegram</h3>
              <div className="flex items-center space-x-2 text-gray-600">
                <span>💬</span>
                <span className="text-sm font-mono">{agent.telegramChatId || 'No configurado'}</span>
              </div>
            </div>
          </div>

          {/* Main Content */}
          <div className="lg:col-span-2 space-y-6">
            {/* About */}
            <div className="card">
              <h2 className="text-xl font-semibold text-gray-900 mb-4">Descripción</h2>
              <p className="text-gray-600 leading-relaxed">{agent.description}</p>

              {/* Stats */}
              <div className="grid grid-cols-2 gap-4 mt-6 pt-6 border-t">
                <div>
                  <span className="text-2xl font-bold text-primary-600">
                    {agent.commands.length}
                  </span>
                  <span className="text-gray-600 ml-1">comandos configurados</span>
                </div>
                <div>
                  <span className="text-2xl font-bold text-primary-600">
                    {agent.events.length}
                  </span>
                  <span className="text-gray-600 ml-1">eventos monitoreados</span>
                </div>
              </div>
            </div>

            {/* Events */}
            <div className="card">
              <h2 className="text-xl font-semibold text-gray-900 mb-4">Eventos Monitoreados</h2>
              <div className="flex flex-wrap gap-2">
                {agent.events.map((event) => (
                  <span
                    key={event}
                    className="px-4 py-2 bg-primary-100 text-primary-700 rounded-lg font-medium"
                  >
                    {event}
                  </span>
                ))}
              </div>
            </div>

            {/* Commands */}
            <div className="card">
              <h2 className="text-xl font-semibold text-gray-900 mb-4">Comandos</h2>
              {agent.commands.length > 0 ? (
                <div className="space-y-3">
                  {agent.commands.map((cmd) => (
                    <div
                      key={cmd.id}
                      className="flex items-center justify-between p-4 bg-gray-50 rounded-lg"
                    >
                      <div className="flex items-center space-x-4">
                        <code className="px-2 py-1 bg-gray-200 text-primary-600 rounded font-mono text-sm">
                          {cmd.trigger}
                        </code>
                        <div>
                          <p className="font-medium text-gray-900">{cmd.name}</p>
                          <p className="text-sm text-gray-500">{cmd.description}</p>
                        </div>
                      </div>
                      <span
                        className={`px-2 py-1 text-xs rounded-full ${
                          cmd.enabled ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-600'
                        }`}
                      >
                        {cmd.enabled ? 'Activo' : 'Inactivo'}
                      </span>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-gray-500 text-center py-4">
                  No hay comandos configurados
                </p>
              )}
              <button className="btn btn-outline w-full mt-4">+ Añadir Comando</button>
            </div>

            {/* Activity Log */}
            <div className="card">
              <div className="flex justify-between items-center mb-4">
                <h2 className="text-xl font-semibold text-gray-900">Actividad Reciente</h2>
              </div>
              <div className="space-y-4">
                {[
                  {
                    action: 'PR Notificada',
                    details: 'Nueva PR #42 en PabloArboledai/profeonline',
                    time: 'Hace 5 min',
                    success: true,
                  },
                  {
                    action: 'Comando Ejecutado',
                    details: '/prs - Listado de PRs enviado',
                    time: 'Hace 15 min',
                    success: true,
                  },
                  {
                    action: 'Issue Creado',
                    details: 'Issue #15 creado desde Telegram',
                    time: 'Hace 1 hora',
                    success: true,
                  },
                ].map((log, index) => (
                  <div key={index} className="flex items-start space-x-3 pb-4 border-b last:border-0">
                    <span className={`text-lg ${log.success ? '✅' : '❌'}`}>
                      {log.success ? '✅' : '❌'}
                    </span>
                    <div className="flex-1">
                      <p className="font-medium text-gray-900">{log.action}</p>
                      <p className="text-sm text-gray-500">{log.details}</p>
                    </div>
                    <span className="text-sm text-gray-400">{log.time}</span>
                  </div>
                ))}
              </div>
              <button className="btn btn-outline w-full mt-4">Ver todo el historial</button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

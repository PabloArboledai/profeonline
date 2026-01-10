import React, { useState } from 'react';
import { useAgents } from '../context/AgentsContext';
import { SearchBar, AgentCard, LoadingSpinner } from '../components';
import { AgentFilters } from '../services/agentService';

export const AgentsPage: React.FC = () => {
  const { agents, loading, error, searchAgents, filters } = useAgents();
  const [localFilters, setLocalFilters] = useState<AgentFilters>(filters);

  const handleSearch = (query: string) => {
    const newFilters = { ...localFilters, search: query };
    setLocalFilters(newFilters);
    searchAgents(newFilters);
  };

  const handleFilterChange = (key: keyof AgentFilters, value: string | undefined) => {
    const newFilters = { ...localFilters, [key]: value || undefined };
    setLocalFilters(newFilters);
    searchAgents(newFilters);
  };

  const clearFilters = () => {
    setLocalFilters({});
    searchAgents({});
  };

  const hasActiveFilters = Object.values(localFilters).some((v) => v !== undefined && v !== '');

  return (
    <div className="bg-gray-50 min-h-screen">
      {/* Header */}
      <div className="bg-white shadow-sm">
        <div className="container-custom py-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">Mis Agentes</h1>
          <p className="text-gray-600">
            Gestiona tus agentes de automatización GitHub-Telegram
          </p>
        </div>
      </div>

      <div className="container-custom py-8">
        <div className="grid lg:grid-cols-4 gap-8">
          {/* Filters Sidebar */}
          <div className="lg:col-span-1">
            <div className="card sticky top-20">
              <div className="flex justify-between items-center mb-4">
                <h2 className="text-lg font-semibold">Filtros</h2>
                {hasActiveFilters && (
                  <button
                    onClick={clearFilters}
                    className="text-sm text-primary-600 hover:text-primary-700"
                  >
                    Limpiar
                  </button>
                )}
              </div>

              {/* Search */}
              <div className="mb-6">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Buscar
                </label>
                <SearchBar
                  onSearch={handleSearch}
                  placeholder="Nombre o repositorio..."
                />
              </div>

              {/* Status Filter */}
              <div className="mb-6">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Estado
                </label>
                <select
                  value={localFilters.status || ''}
                  onChange={(e) =>
                    handleFilterChange('status', e.target.value as AgentFilters['status'])
                  }
                  className="input"
                >
                  <option value="">Todos los estados</option>
                  <option value="active">Activo</option>
                  <option value="inactive">Inactivo</option>
                  <option value="configuring">Configurando</option>
                </select>
              </div>

              {/* Repository Filter */}
              <div className="mb-6">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Repositorio
                </label>
                <input
                  type="text"
                  value={localFilters.repository || ''}
                  onChange={(e) => handleFilterChange('repository', e.target.value)}
                  placeholder="Filtrar por repo..."
                  className="input"
                />
              </div>

              {/* Create Agent Button */}
              <button className="btn btn-primary w-full mt-4">
                + Crear Nuevo Agente
              </button>
            </div>
          </div>

          {/* Results */}
          <div className="lg:col-span-3">
            {/* Results Count */}
            <div className="flex justify-between items-center mb-6">
              <p className="text-gray-600">
                {loading ? 'Buscando...' : `${agents.length} agentes encontrados`}
              </p>
              <select className="input w-auto">
                <option value="recent">Más recientes</option>
                <option value="active">Más activos</option>
                <option value="name">Por nombre</option>
              </select>
            </div>

            {/* Error Message */}
            {error && (
              <div className="bg-red-50 text-red-600 p-4 rounded-lg mb-6">
                {error}
              </div>
            )}

            {/* Loading */}
            {loading && <LoadingSpinner text="Cargando agentes..." />}

            {/* Results Grid */}
            {!loading && agents.length > 0 && (
              <div className="grid md:grid-cols-2 gap-6">
                {agents.map((agent) => (
                  <AgentCard key={agent.id} agent={agent} />
                ))}
              </div>
            )}

            {/* No Results */}
            {!loading && agents.length === 0 && (
              <div className="text-center py-12">
                <div className="text-5xl mb-4">🤖</div>
                <h3 className="text-xl font-semibold text-gray-900 mb-2">
                  No se encontraron agentes
                </h3>
                <p className="text-gray-600 mb-4">
                  Crea tu primer agente para empezar a automatizar
                </p>
                <button className="btn btn-primary">
                  Crear Agente
                </button>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

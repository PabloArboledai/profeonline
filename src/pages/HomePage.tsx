import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAgents } from '../context/AgentsContext';
import { SearchBar, AgentCard, FeatureCard, LoadingSpinner } from '../components';
import { features } from '../services';

export const HomePage: React.FC = () => {
  const navigate = useNavigate();
  const { agents, loading, searchAgents } = useAgents();

  const handleSearch = (query: string) => {
    searchAgents({ search: query });
    navigate('/agentes');
  };

  const activeAgents = agents.filter((a) => a.status === 'active').slice(0, 3);

  return (
    <div>
      {/* Hero Section */}
      <section className="bg-gradient-to-br from-primary-600 to-primary-800 text-white py-20">
        <div className="container-custom">
          <div className="max-w-3xl mx-auto text-center">
            <h1 className="text-4xl md:text-5xl font-bold mb-6">
              Automatiza GitHub desde Telegram
            </h1>
            <p className="text-xl text-primary-100 mb-8">
              Conecta tus repositorios de GitHub con Telegram. Crea agentes inteligentes
              que gestionan issues, PRs, workflows y más desde tu chat.
            </p>
            <div className="max-w-xl mx-auto">
              <SearchBar onSearch={handleSearch} placeholder="Buscar agentes, repositorios..." />
            </div>
            <div className="flex flex-wrap justify-center gap-2 mt-6">
              {['Pull Requests', 'Issues', 'CI/CD', 'Releases'].map((feature) => (
                <span
                  key={feature}
                  className="px-4 py-2 bg-white/20 rounded-full text-sm font-medium"
                >
                  {feature}
                </span>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* Stats Section */}
      <section className="py-12 bg-gray-50">
        <div className="container-custom">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-8">
            <div className="text-center">
              <div className="text-3xl md:text-4xl font-bold text-primary-600">1K+</div>
              <div className="text-gray-600 mt-1">Agentes Activos</div>
            </div>
            <div className="text-center">
              <div className="text-3xl md:text-4xl font-bold text-primary-600">50K+</div>
              <div className="text-gray-600 mt-1">Mensajes/día</div>
            </div>
            <div className="text-center">
              <div className="text-3xl md:text-4xl font-bold text-primary-600">500+</div>
              <div className="text-gray-600 mt-1">Repositorios</div>
            </div>
            <div className="text-center">
              <div className="text-3xl md:text-4xl font-bold text-primary-600">99.9%</div>
              <div className="text-gray-600 mt-1">Uptime</div>
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-16">
        <div className="container-custom">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold text-gray-900">Funcionalidades</h2>
            <p className="text-gray-600 mt-2">Todo lo que necesitas para automatizar tu workflow</p>
          </div>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {features.map((feature) => (
              <FeatureCard key={feature.id} feature={feature} />
            ))}
          </div>
        </div>
      </section>

      {/* Active Agents Section */}
      <section className="py-16 bg-gray-50">
        <div className="container-custom">
          <div className="flex justify-between items-center mb-8">
            <div>
              <h2 className="text-3xl font-bold text-gray-900">Agentes Populares</h2>
              <p className="text-gray-600 mt-2">Los agentes más utilizados por la comunidad</p>
            </div>
            <Link to="/agentes" className="btn btn-outline hidden md:block">
              Ver todos
            </Link>
          </div>

          {loading ? (
            <LoadingSpinner />
          ) : (
            <div className="grid md:grid-cols-3 gap-6">
              {activeAgents.map((agent) => (
                <AgentCard key={agent.id} agent={agent} />
              ))}
            </div>
          )}

          <div className="text-center mt-8 md:hidden">
            <Link to="/agentes" className="btn btn-outline">
              Ver todos los agentes
            </Link>
          </div>
        </div>
      </section>

      {/* How it Works Section */}
      <section className="py-16">
        <div className="container-custom">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold text-gray-900">¿Cómo funciona?</h2>
            <p className="text-gray-600 mt-2">En 3 simples pasos</p>
          </div>
          <div className="grid md:grid-cols-3 gap-8">
            <div className="text-center">
              <div className="w-16 h-16 bg-primary-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <span className="text-2xl">🔗</span>
              </div>
              <h3 className="text-xl font-semibold mb-2">1. Conecta</h3>
              <p className="text-gray-600">
                Vincula tu cuenta de GitHub y tu bot de Telegram con ProfeOnline.
              </p>
            </div>
            <div className="text-center">
              <div className="w-16 h-16 bg-primary-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <span className="text-2xl">⚙️</span>
              </div>
              <h3 className="text-xl font-semibold mb-2">2. Configura</h3>
              <p className="text-gray-600">
                Crea agentes y define qué eventos de GitHub quieres monitorear.
              </p>
            </div>
            <div className="text-center">
              <div className="w-16 h-16 bg-primary-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <span className="text-2xl">🚀</span>
              </div>
              <h3 className="text-xl font-semibold mb-2">3. Automatiza</h3>
              <p className="text-gray-600">
                Recibe notificaciones y ejecuta comandos de GitHub desde Telegram.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Use Cases Section */}
      <section className="py-16 bg-gray-50">
        <div className="container-custom">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold text-gray-900">Casos de Uso</h2>
            <p className="text-gray-600 mt-2">Descubre cómo otros equipos usan ProfeOnline</p>
          </div>
          <div className="grid md:grid-cols-2 gap-8">
            <div className="card">
              <div className="flex items-start space-x-4">
                <span className="text-3xl">🔔</span>
                <div>
                  <h3 className="text-xl font-semibold mb-2">Notificaciones de PR</h3>
                  <p className="text-gray-600">
                    Recibe alertas en tu grupo de Telegram cuando se abren, aprueban o mergean
                    Pull Requests en tus repositorios.
                  </p>
                </div>
              </div>
            </div>
            <div className="card">
              <div className="flex items-start space-x-4">
                <span className="text-3xl">📋</span>
                <div>
                  <h3 className="text-xl font-semibold mb-2">Gestión de Issues</h3>
                  <p className="text-gray-600">
                    Crea, cierra y etiqueta issues directamente desde Telegram sin abrir GitHub.
                  </p>
                </div>
              </div>
            </div>
            <div className="card">
              <div className="flex items-start space-x-4">
                <span className="text-3xl">⚙️</span>
                <div>
                  <h3 className="text-xl font-semibold mb-2">Monitor de CI/CD</h3>
                  <p className="text-gray-600">
                    Monitorea el estado de tus workflows de GitHub Actions y recibe alertas de fallos.
                  </p>
                </div>
              </div>
            </div>
            <div className="card">
              <div className="flex items-start space-x-4">
                <span className="text-3xl">🚀</span>
                <div>
                  <h3 className="text-xl font-semibold mb-2">Releases Automáticos</h3>
                  <p className="text-gray-600">
                    Anuncia automáticamente nuevos releases en tus canales de Telegram.
                  </p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 bg-primary-600">
        <div className="container-custom text-center">
          <h2 className="text-3xl md:text-4xl font-bold text-white mb-4">
            ¿Listo para automatizar?
          </h2>
          <p className="text-xl text-primary-100 mb-8 max-w-2xl mx-auto">
            Conecta tu GitHub con Telegram y empieza a gestionar tus repositorios
            de forma más eficiente.
          </p>
          <div className="flex flex-col sm:flex-row justify-center gap-4">
            <button className="btn bg-white text-primary-600 hover:bg-gray-100 px-8 py-3">
              Conectar GitHub
            </button>
            <button className="btn border-2 border-white text-white hover:bg-white/10 px-8 py-3">
              Ver Documentación
            </button>
          </div>
        </div>
      </section>
    </div>
  );
};

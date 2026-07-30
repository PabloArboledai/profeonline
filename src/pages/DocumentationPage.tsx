import React from 'react';
import { availableEvents } from '../services';

export const DocumentationPage: React.FC = () => {
  const codeExamples = {
    webhook: `// Ejemplo de configuración del Webhook
POST /api/webhooks/github
Content-Type: application/json
X-GitHub-Event: pull_request

{
  "action": "opened",
  "pull_request": {
    "title": "Nueva funcionalidad",
    "number": 42
  }
}`,
    telegramCommand: `// Comandos disponibles en Telegram

/prs          - Lista PRs abiertas
/issues       - Lista issues abiertos
/ci           - Estado del último workflow
/merge <num>  - Merge PR específica
/close <num>  - Cierra issue
/help         - Muestra ayuda`,
  };

  return (
    <div>
      {/* Hero */}
      <section className="bg-gradient-to-br from-primary-600 to-primary-800 text-white py-20">
        <div className="container-custom text-center">
          <h1 className="text-4xl md:text-5xl font-bold mb-6">Documentación</h1>
          <p className="text-xl text-primary-100 max-w-3xl mx-auto">
            Guía completa para configurar y usar ProfeOnline. Aprende a conectar
            GitHub con Telegram y automatiza tu workflow de desarrollo.
          </p>
        </div>
      </section>

      {/* Quick Start */}
      <section className="py-16">
        <div className="container-custom">
          <div className="max-w-4xl mx-auto">
            <h2 className="text-3xl font-bold text-gray-900 mb-8">🚀 Quick Start</h2>
            
            <div className="space-y-8">
              <div className="card">
                <h3 className="text-xl font-semibold text-gray-900 mb-4">
                  1. Crear Bot de Telegram
                </h3>
                <ol className="list-decimal list-inside space-y-2 text-gray-600">
                  <li>Abre Telegram y busca <code className="bg-gray-100 px-2 py-1 rounded">@BotFather</code></li>
                  <li>Envía el comando <code className="bg-gray-100 px-2 py-1 rounded">/newbot</code></li>
                  <li>Sigue las instrucciones para crear tu bot</li>
                  <li>Guarda el token que te proporciona BotFather</li>
                </ol>
              </div>

              <div className="card">
                <h3 className="text-xl font-semibold text-gray-900 mb-4">
                  2. Conectar GitHub
                </h3>
                <ol className="list-decimal list-inside space-y-2 text-gray-600">
                  <li>Ve a tu repositorio en GitHub</li>
                  <li>Settings → Webhooks → Add webhook</li>
                  <li>Payload URL: <code className="bg-gray-100 px-2 py-1 rounded">https://api.profeonline.com/webhooks/github</code></li>
                  <li>Content type: <code className="bg-gray-100 px-2 py-1 rounded">application/json</code></li>
                  <li>Selecciona los eventos que quieres recibir</li>
                </ol>
              </div>

              <div className="card">
                <h3 className="text-xl font-semibold text-gray-900 mb-4">
                  3. Crear Agente
                </h3>
                <ol className="list-decimal list-inside space-y-2 text-gray-600">
                  <li>En ProfeOnline, ve a "Mis Agentes"</li>
                  <li>Click en "Crear Nuevo Agente"</li>
                  <li>Selecciona el repositorio y chat de Telegram</li>
                  <li>Configura los eventos a monitorear</li>
                  <li>Añade comandos personalizados (opcional)</li>
                </ol>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Events */}
      <section className="py-16 bg-gray-50">
        <div className="container-custom">
          <div className="max-w-4xl mx-auto">
            <h2 className="text-3xl font-bold text-gray-900 mb-8">📡 Eventos Soportados</h2>
            <div className="grid md:grid-cols-2 gap-4">
              {availableEvents.map((event) => (
                <div key={event.value} className="card flex items-start space-x-4">
                  <span className="text-2xl">{event.icon}</span>
                  <div>
                    <h3 className="font-semibold text-gray-900">{event.label}</h3>
                    <p className="text-sm text-gray-500 font-mono">{event.value}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* Commands */}
      <section className="py-16">
        <div className="container-custom">
          <div className="max-w-4xl mx-auto">
            <h2 className="text-3xl font-bold text-gray-900 mb-8">⌨️ Comandos de Telegram</h2>
            <div className="card">
              <pre className="bg-gray-900 text-green-400 p-6 rounded-lg overflow-x-auto text-sm">
                {codeExamples.telegramCommand}
              </pre>
            </div>
            
            <div className="mt-8 space-y-4">
              <div className="card">
                <h3 className="font-semibold text-gray-900 mb-2">/prs [estado]</h3>
                <p className="text-gray-600">Lista las Pull Requests. Opcional: filtrar por estado (open, closed, merged)</p>
              </div>
              <div className="card">
                <h3 className="font-semibold text-gray-900 mb-2">/issues [estado]</h3>
                <p className="text-gray-600">Lista los issues del repositorio. Opcional: filtrar por estado</p>
              </div>
              <div className="card">
                <h3 className="font-semibold text-gray-900 mb-2">/merge &lt;número&gt;</h3>
                <p className="text-gray-600">Hace merge de la PR especificada</p>
              </div>
              <div className="card">
                <h3 className="font-semibold text-gray-900 mb-2">/ci</h3>
                <p className="text-gray-600">Muestra el estado del último workflow de CI/CD</p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Webhook Example */}
      <section className="py-16 bg-gray-50">
        <div className="container-custom">
          <div className="max-w-4xl mx-auto">
            <h2 className="text-3xl font-bold text-gray-900 mb-8">🔗 API & Webhooks</h2>
            <div className="card">
              <h3 className="font-semibold text-gray-900 mb-4">Ejemplo de Payload</h3>
              <pre className="bg-gray-900 text-green-400 p-6 rounded-lg overflow-x-auto text-sm">
                {codeExamples.webhook}
              </pre>
            </div>
          </div>
        </div>
      </section>

      {/* FAQ */}
      <section className="py-16">
        <div className="container-custom">
          <div className="max-w-4xl mx-auto">
            <h2 className="text-3xl font-bold text-gray-900 mb-8">❓ Preguntas Frecuentes</h2>
            <div className="space-y-4">
              {[
                {
                  q: '¿Puedo usar ProfeOnline con repositorios privados?',
                  a: 'Sí, ProfeOnline funciona tanto con repositorios públicos como privados. Solo necesitas dar los permisos adecuados al configurar el webhook.',
                },
                {
                  q: '¿Cuántos agentes puedo crear?',
                  a: 'En el plan gratuito puedes crear hasta 3 agentes. Los planes de pago permiten agentes ilimitados.',
                },
                {
                  q: '¿Los mensajes son seguros?',
                  a: 'Sí, toda la comunicación está cifrada. No almacenamos contenido de mensajes, solo metadatos para el funcionamiento del servicio.',
                },
                {
                  q: '¿Puedo usar un bot de Telegram existente?',
                  a: 'Sí, puedes conectar cualquier bot de Telegram del que tengas el token de acceso.',
                },
              ].map((faq, index) => (
                <div key={index} className="card">
                  <h3 className="font-semibold text-gray-900">{faq.q}</h3>
                  <p className="text-gray-600 mt-2">{faq.a}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="py-20 bg-primary-600">
        <div className="container-custom text-center">
          <h2 className="text-3xl md:text-4xl font-bold text-white mb-4">
            ¿Necesitas más ayuda?
          </h2>
          <p className="text-xl text-primary-100 mb-8 max-w-2xl mx-auto">
            Únete a nuestra comunidad en Telegram o abre un issue en GitHub.
          </p>
          <div className="flex flex-col sm:flex-row justify-center gap-4">
            <a
              href="https://t.me/profeonline_community"
              className="btn bg-white text-primary-600 hover:bg-gray-100 px-8 py-3"
            >
              Comunidad Telegram
            </a>
            <a
              href="https://github.com/PabloArboledai/profeonline/issues"
              className="btn border-2 border-white text-white hover:bg-white/10 px-8 py-3"
            >
              GitHub Issues
            </a>
          </div>
        </div>
      </section>
    </div>
  );
};

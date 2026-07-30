import React, { useState } from 'react';

export const ContactPage: React.FC = () => {
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    subject: '',
    message: '',
  });
  const [submitted, setSubmitted] = useState(false);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    // Simular envío
    setSubmitted(true);
    setFormData({ name: '', email: '', subject: '', message: '' });
  };

  const handleChange = (
    e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>
  ) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const contactInfo = [
    {
      icon: '💬',
      title: 'Telegram',
      content: '@profeonline_support',
      description: 'Respuesta en minutos',
    },
    {
      icon: '📧',
      title: 'Email',
      content: 'support@profeonline.com',
      description: 'Respondemos en 24h',
    },
    {
      icon: '🐙',
      title: 'GitHub',
      content: 'github.com/PabloArboledai',
      description: 'Issues y contribuciones',
    },
  ];

  const faqs = [
    {
      question: '¿Cómo conecto mi bot de Telegram?',
      answer:
        'Crea un bot con @BotFather, obtén el token, y pégalo en la configuración de tu agente en ProfeOnline.',
    },
    {
      question: '¿ProfeOnline es gratuito?',
      answer:
        'Sí, ofrecemos un plan gratuito con hasta 3 agentes. Para funcionalidades avanzadas, consulta nuestros planes premium.',
    },
    {
      question: '¿Puedo usar varios repositorios?',
      answer:
        'Sí, puedes conectar múltiples repositorios de GitHub y crear agentes independientes para cada uno.',
    },
    {
      question: '¿Los datos de mi repositorio están seguros?',
      answer:
        'Solo accedemos a los eventos que configuras. No almacenamos código fuente ni datos sensibles de tus repositorios.',
    },
  ];

  return (
    <div>
      {/* Hero */}
      <section className="bg-gradient-to-br from-primary-600 to-primary-800 text-white py-20">
        <div className="container-custom text-center">
          <h1 className="text-4xl md:text-5xl font-bold mb-6">Contacto</h1>
          <p className="text-xl text-primary-100 max-w-2xl mx-auto">
            ¿Tienes preguntas o necesitas ayuda? Estamos aquí para asistirte
            en la configuración de tus agentes.
          </p>
        </div>
      </section>

      {/* Contact Info Cards */}
      <section className="py-12 -mt-10">
        <div className="container-custom">
          <div className="grid md:grid-cols-3 gap-6">
            {contactInfo.map((info, index) => (
              <div key={index} className="card text-center">
                <span className="text-4xl">{info.icon}</span>
                <h3 className="text-xl font-semibold text-gray-900 mt-4">{info.title}</h3>
                <p className="text-primary-600 font-medium mt-2">{info.content}</p>
                <p className="text-gray-500 text-sm mt-1">{info.description}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Contact Form & FAQ */}
      <section className="py-16">
        <div className="container-custom">
          <div className="grid lg:grid-cols-2 gap-12">
            {/* Contact Form */}
            <div>
              <h2 className="text-3xl font-bold text-gray-900 mb-6">Envíanos un mensaje</h2>

              {submitted && (
                <div className="bg-green-50 text-green-700 p-4 rounded-lg mb-6">
                  <div className="flex items-center">
                    <span className="text-2xl mr-2">✅</span>
                    <div>
                      <p className="font-semibold">¡Mensaje enviado!</p>
                      <p className="text-sm">Te responderemos lo antes posible.</p>
                    </div>
                  </div>
                </div>
              )}

              <form onSubmit={handleSubmit} className="space-y-6">
                <div className="grid md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Nombre
                    </label>
                    <input
                      type="text"
                      name="name"
                      value={formData.name}
                      onChange={handleChange}
                      required
                      className="input"
                      placeholder="Tu nombre"
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Email
                    </label>
                    <input
                      type="email"
                      name="email"
                      value={formData.email}
                      onChange={handleChange}
                      required
                      className="input"
                      placeholder="tu@email.com"
                    />
                  </div>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Asunto
                  </label>
                  <select
                    name="subject"
                    value={formData.subject}
                    onChange={handleChange}
                    required
                    className="input"
                  >
                    <option value="">Selecciona un asunto</option>
                    <option value="setup">Ayuda con configuración</option>
                    <option value="bug">Reportar un bug</option>
                    <option value="feature">Solicitar funcionalidad</option>
                    <option value="billing">Facturación</option>
                    <option value="other">Otro</option>
                  </select>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Mensaje
                  </label>
                  <textarea
                    name="message"
                    value={formData.message}
                    onChange={handleChange}
                    required
                    rows={5}
                    className="input resize-none"
                    placeholder="Describe tu consulta con el mayor detalle posible..."
                  />
                </div>

                <button type="submit" className="btn btn-primary w-full py-3">
                  Enviar mensaje
                </button>
              </form>
            </div>

            {/* FAQ */}
            <div>
              <h2 className="text-3xl font-bold text-gray-900 mb-6">Preguntas Frecuentes</h2>
              <div className="space-y-4">
                {faqs.map((faq, index) => (
                  <div key={index} className="card">
                    <h3 className="font-semibold text-gray-900">{faq.question}</h3>
                    <p className="text-gray-600 mt-2">{faq.answer}</p>
                  </div>
                ))}
              </div>

              <div className="mt-8 p-6 bg-primary-50 rounded-xl">
                <h3 className="font-semibold text-gray-900 mb-2">
                  ¿Prefieres ayuda en tiempo real?
                </h3>
                <p className="text-gray-600 mb-4">
                  Únete a nuestra comunidad de Telegram para soporte instantáneo.
                </p>
                <a
                  href="https://t.me/profeonline_community"
                  className="btn btn-primary inline-block"
                >
                  Unirse a Telegram
                </a>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* GitHub Section */}
      <section className="py-16 bg-gray-50">
        <div className="container-custom text-center">
          <h2 className="text-3xl font-bold text-gray-900 mb-4">Open Source</h2>
          <p className="text-gray-600 max-w-2xl mx-auto mb-8">
            ProfeOnline es un proyecto de código abierto. Puedes contribuir, reportar bugs
            o solicitar funcionalidades directamente en GitHub.
          </p>
          <div className="flex justify-center gap-4">
            <a
              href="https://github.com/PabloArboledai/profeonline"
              className="btn btn-primary"
            >
              ⭐ Star en GitHub
            </a>
            <a
              href="https://github.com/PabloArboledai/profeonline/issues/new"
              className="btn btn-outline"
            >
              Reportar Issue
            </a>
          </div>
        </div>
      </section>
    </div>
  );
};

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
      icon: '📧',
      title: 'Email',
      content: 'info@profeonline.com',
      description: 'Respondemos en menos de 24 horas',
    },
    {
      icon: '📱',
      title: 'Teléfono',
      content: '+34 900 123 456',
      description: 'Lun-Vie 9:00-18:00',
    },
    {
      icon: '📍',
      title: 'Dirección',
      content: 'Madrid, España',
      description: 'Calle Ejemplo 123',
    },
  ];

  const faqs = [
    {
      question: '¿Cómo me registro como profesor?',
      answer:
        'Puedes registrarte haciendo clic en "Soy Profesor" en la página principal y completando el formulario de registro.',
    },
    {
      question: '¿Cómo funcionan las clases online?',
      answer:
        'Las clases se realizan a través de nuestra plataforma de videollamadas integrada. Solo necesitas conexión a internet y un dispositivo con cámara.',
    },
    {
      question: '¿Cuál es el método de pago?',
      answer:
        'Aceptamos tarjetas de crédito/débito y PayPal. El pago se procesa de forma segura antes de cada clase.',
    },
    {
      question: '¿Puedo cancelar una clase reservada?',
      answer:
        'Sí, puedes cancelar hasta 24 horas antes de la clase para obtener un reembolso completo.',
    },
  ];

  return (
    <div>
      {/* Hero */}
      <section className="bg-gradient-to-br from-primary-600 to-primary-800 text-white py-20">
        <div className="container-custom text-center">
          <h1 className="text-4xl md:text-5xl font-bold mb-6">Contacto</h1>
          <p className="text-xl text-primary-100 max-w-2xl mx-auto">
            ¿Tienes alguna pregunta? Estamos aquí para ayudarte. Contáctanos y te
            responderemos lo antes posible.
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
                    <option value="general">Consulta general</option>
                    <option value="support">Soporte técnico</option>
                    <option value="billing">Facturación</option>
                    <option value="teacher">Quiero ser profesor</option>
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
                    placeholder="¿En qué podemos ayudarte?"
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
                  ¿No encuentras lo que buscas?
                </h3>
                <p className="text-gray-600 mb-4">
                  Visita nuestro centro de ayuda para más información.
                </p>
                <button className="btn btn-outline">Ir al Centro de Ayuda</button>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Map placeholder */}
      <section className="h-96 bg-gray-200 relative">
        <div className="absolute inset-0 flex items-center justify-center">
          <div className="text-center">
            <span className="text-6xl">📍</span>
            <p className="text-gray-600 mt-4">Mapa de ubicación</p>
            <p className="text-gray-500 text-sm">Madrid, España</p>
          </div>
        </div>
      </section>
    </div>
  );
};

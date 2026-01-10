import React from 'react';

export const AboutPage: React.FC = () => {
  const teamMembers = [
    {
      name: 'Pablo Arboleda',
      role: 'Fundador & CEO',
      avatar: 'https://api.dicebear.com/7.x/avataaars/svg?seed=Pablo',
      bio: 'Apasionado por la educación y la tecnología.',
    },
    {
      name: 'Sara Martínez',
      role: 'Directora de Producto',
      avatar: 'https://api.dicebear.com/7.x/avataaars/svg?seed=Sara',
      bio: 'Experiencia en startups EdTech.',
    },
    {
      name: 'Alejandro González',
      role: 'CTO',
      avatar: 'https://api.dicebear.com/7.x/avataaars/svg?seed=Alejandro',
      bio: 'Ingeniero con pasión por crear soluciones.',
    },
  ];

  const values = [
    {
      icon: '🎯',
      title: 'Excelencia',
      description: 'Seleccionamos cuidadosamente a los mejores profesores para garantizar una educación de calidad.',
    },
    {
      icon: '🤝',
      title: 'Accesibilidad',
      description: 'Creemos que la educación de calidad debe estar al alcance de todos.',
    },
    {
      icon: '💡',
      title: 'Innovación',
      description: 'Utilizamos la tecnología para mejorar la experiencia de aprendizaje.',
    },
    {
      icon: '❤️',
      title: 'Pasión',
      description: 'Nos apasiona conectar estudiantes con profesores que transforman vidas.',
    },
  ];

  return (
    <div>
      {/* Hero */}
      <section className="bg-gradient-to-br from-primary-600 to-primary-800 text-white py-20">
        <div className="container-custom text-center">
          <h1 className="text-4xl md:text-5xl font-bold mb-6">Sobre ProfeOnline</h1>
          <p className="text-xl text-primary-100 max-w-3xl mx-auto">
            Somos una plataforma comprometida con democratizar el acceso a la educación
            personalizada, conectando estudiantes con profesores excepcionales de todo el
            mundo.
          </p>
        </div>
      </section>

      {/* Mission */}
      <section className="py-16">
        <div className="container-custom">
          <div className="grid md:grid-cols-2 gap-12 items-center">
            <div>
              <h2 className="text-3xl font-bold text-gray-900 mb-4">Nuestra Misión</h2>
              <p className="text-gray-600 text-lg leading-relaxed mb-4">
                En ProfeOnline creemos que cada estudiante merece acceso a profesores
                excepcionales, sin importar dónde viva o cuál sea su horario.
              </p>
              <p className="text-gray-600 text-lg leading-relaxed">
                Nuestra misión es hacer que la educación personalizada sea accesible,
                conveniente y efectiva para todos, utilizando la tecnología para derribar
                las barreras tradicionales del aprendizaje.
              </p>
            </div>
            <div className="bg-primary-50 rounded-2xl p-8">
              <div className="grid grid-cols-2 gap-6 text-center">
                <div>
                  <div className="text-4xl font-bold text-primary-600">500+</div>
                  <div className="text-gray-600 mt-1">Profesores verificados</div>
                </div>
                <div>
                  <div className="text-4xl font-bold text-primary-600">10K+</div>
                  <div className="text-gray-600 mt-1">Estudiantes activos</div>
                </div>
                <div>
                  <div className="text-4xl font-bold text-primary-600">50K+</div>
                  <div className="text-gray-600 mt-1">Clases completadas</div>
                </div>
                <div>
                  <div className="text-4xl font-bold text-primary-600">4.9</div>
                  <div className="text-gray-600 mt-1">Calificación media</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Values */}
      <section className="py-16 bg-gray-50">
        <div className="container-custom">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold text-gray-900">Nuestros Valores</h2>
            <p className="text-gray-600 mt-2">Los principios que guían todo lo que hacemos</p>
          </div>
          <div className="grid md:grid-cols-4 gap-6">
            {values.map((value, index) => (
              <div key={index} className="card text-center">
                <div className="text-4xl mb-4">{value.icon}</div>
                <h3 className="text-xl font-semibold text-gray-900 mb-2">{value.title}</h3>
                <p className="text-gray-600">{value.description}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Team */}
      <section className="py-16">
        <div className="container-custom">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold text-gray-900">Nuestro Equipo</h2>
            <p className="text-gray-600 mt-2">Las personas detrás de ProfeOnline</p>
          </div>
          <div className="grid md:grid-cols-3 gap-8 max-w-4xl mx-auto">
            {teamMembers.map((member, index) => (
              <div key={index} className="card text-center">
                <img
                  src={member.avatar}
                  alt={member.name}
                  className="w-24 h-24 rounded-full mx-auto mb-4"
                />
                <h3 className="text-xl font-semibold text-gray-900">{member.name}</h3>
                <p className="text-primary-600 font-medium mt-1">{member.role}</p>
                <p className="text-gray-600 mt-2">{member.bio}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Story */}
      <section className="py-16 bg-gray-50">
        <div className="container-custom">
          <div className="max-w-3xl mx-auto text-center">
            <h2 className="text-3xl font-bold text-gray-900 mb-6">Nuestra Historia</h2>
            <p className="text-gray-600 text-lg leading-relaxed mb-4">
              ProfeOnline nació en 2024 de una idea simple: hacer que encontrar el profesor
              perfecto sea tan fácil como pedir comida a domicilio.
            </p>
            <p className="text-gray-600 text-lg leading-relaxed mb-4">
              Después de experimentar de primera mano las dificultades de encontrar tutores
              de calidad, decidimos crear una plataforma que conectara a estudiantes con
              profesores verificados de manera rápida, sencilla y efectiva.
            </p>
            <p className="text-gray-600 text-lg leading-relaxed">
              Hoy, ProfeOnline es la plataforma líder de tutorías online en España, con
              miles de profesores y estudiantes que confían en nosotros cada día.
            </p>
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="py-20 bg-primary-600">
        <div className="container-custom text-center">
          <h2 className="text-3xl md:text-4xl font-bold text-white mb-4">
            ¿Quieres formar parte de nuestra comunidad?
          </h2>
          <p className="text-xl text-primary-100 mb-8 max-w-2xl mx-auto">
            Ya seas estudiante o profesor, hay un lugar para ti en ProfeOnline.
          </p>
          <div className="flex flex-col sm:flex-row justify-center gap-4">
            <button className="btn bg-white text-primary-600 hover:bg-gray-100 px-8 py-3">
              Empezar a aprender
            </button>
            <button className="btn border-2 border-white text-white hover:bg-white/10 px-8 py-3">
              Convertirme en profesor
            </button>
          </div>
        </div>
      </section>
    </div>
  );
};

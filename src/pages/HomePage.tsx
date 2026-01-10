import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useTeachers } from '../context/TeachersContext';
import { SearchBar, TeacherCard, SubjectCard, LoadingSpinner } from '../components';
import { subjects } from '../services';

export const HomePage: React.FC = () => {
  const navigate = useNavigate();
  const { teachers, loading, searchTeachers } = useTeachers();

  const handleSearch = (query: string) => {
    searchTeachers({ search: query });
    navigate('/profesores');
  };

  const handleSubjectClick = (subjectName: string) => {
    searchTeachers({ subject: subjectName });
    navigate('/profesores');
  };

  const topTeachers = teachers.slice(0, 3);

  return (
    <div>
      {/* Hero Section */}
      <section className="bg-gradient-to-br from-primary-600 to-primary-800 text-white py-20">
        <div className="container-custom">
          <div className="max-w-3xl mx-auto text-center">
            <h1 className="text-4xl md:text-5xl font-bold mb-6">
              Encuentra al profesor perfecto para ti
            </h1>
            <p className="text-xl text-primary-100 mb-8">
              Conectamos estudiantes con profesores cualificados para clases particulares
              online. Aprende cualquier materia, a tu ritmo, desde cualquier lugar.
            </p>
            <div className="max-w-xl mx-auto">
              <SearchBar onSearch={handleSearch} />
            </div>
            <div className="flex flex-wrap justify-center gap-2 mt-6">
              {['Matemáticas', 'Inglés', 'Programación', 'Piano'].map((subject) => (
                <button
                  key={subject}
                  onClick={() => handleSubjectClick(subject)}
                  className="px-4 py-2 bg-white/20 hover:bg-white/30 rounded-full text-sm font-medium transition-colors"
                >
                  {subject}
                </button>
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
              <div className="text-3xl md:text-4xl font-bold text-primary-600">500+</div>
              <div className="text-gray-600 mt-1">Profesores</div>
            </div>
            <div className="text-center">
              <div className="text-3xl md:text-4xl font-bold text-primary-600">10K+</div>
              <div className="text-gray-600 mt-1">Estudiantes</div>
            </div>
            <div className="text-center">
              <div className="text-3xl md:text-4xl font-bold text-primary-600">50+</div>
              <div className="text-gray-600 mt-1">Materias</div>
            </div>
            <div className="text-center">
              <div className="text-3xl md:text-4xl font-bold text-primary-600">4.9</div>
              <div className="text-gray-600 mt-1">Calificación</div>
            </div>
          </div>
        </div>
      </section>

      {/* Subjects Section */}
      <section className="py-16">
        <div className="container-custom">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold text-gray-900">Materias Populares</h2>
            <p className="text-gray-600 mt-2">Explora nuestras categorías más buscadas</p>
          </div>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {subjects.map((subject) => (
              <SubjectCard
                key={subject.id}
                subject={subject}
                onClick={() => handleSubjectClick(subject.name)}
              />
            ))}
          </div>
        </div>
      </section>

      {/* Top Teachers Section */}
      <section className="py-16 bg-gray-50">
        <div className="container-custom">
          <div className="flex justify-between items-center mb-8">
            <div>
              <h2 className="text-3xl font-bold text-gray-900">Profesores Destacados</h2>
              <p className="text-gray-600 mt-2">Los mejor valorados por nuestros estudiantes</p>
            </div>
            <Link to="/profesores" className="btn btn-outline hidden md:block">
              Ver todos
            </Link>
          </div>

          {loading ? (
            <LoadingSpinner />
          ) : (
            <div className="grid md:grid-cols-3 gap-6">
              {topTeachers.map((teacher) => (
                <TeacherCard key={teacher.id} teacher={teacher} />
              ))}
            </div>
          )}

          <div className="text-center mt-8 md:hidden">
            <Link to="/profesores" className="btn btn-outline">
              Ver todos los profesores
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
                <span className="text-2xl">🔍</span>
              </div>
              <h3 className="text-xl font-semibold mb-2">1. Busca</h3>
              <p className="text-gray-600">
                Encuentra el profesor perfecto para ti buscando por materia, precio o
                disponibilidad.
              </p>
            </div>
            <div className="text-center">
              <div className="w-16 h-16 bg-primary-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <span className="text-2xl">📅</span>
              </div>
              <h3 className="text-xl font-semibold mb-2">2. Reserva</h3>
              <p className="text-gray-600">
                Elige el horario que mejor te convenga y reserva tu clase online en
                segundos.
              </p>
            </div>
            <div className="text-center">
              <div className="w-16 h-16 bg-primary-100 rounded-full flex items-center justify-center mx-auto mb-4">
                <span className="text-2xl">🎓</span>
              </div>
              <h3 className="text-xl font-semibold mb-2">3. Aprende</h3>
              <p className="text-gray-600">
                Conéctate a tu clase virtual y empieza a aprender con tu profesor
                particular.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 bg-primary-600">
        <div className="container-custom text-center">
          <h2 className="text-3xl md:text-4xl font-bold text-white mb-4">
            ¿Listo para empezar?
          </h2>
          <p className="text-xl text-primary-100 mb-8 max-w-2xl mx-auto">
            Únete a miles de estudiantes que ya están aprendiendo con los mejores
            profesores online.
          </p>
          <div className="flex flex-col sm:flex-row justify-center gap-4">
            <button className="btn bg-white text-primary-600 hover:bg-gray-100 px-8 py-3">
              Soy Estudiante
            </button>
            <button className="btn border-2 border-white text-white hover:bg-white/10 px-8 py-3">
              Soy Profesor
            </button>
          </div>
        </div>
      </section>
    </div>
  );
};

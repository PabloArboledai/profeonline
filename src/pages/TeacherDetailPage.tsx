import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { ITeacher } from '../types';
import { teacherService } from '../services';
import { LoadingSpinner } from '../components';

export const TeacherDetailPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const [teacher, setTeacher] = useState<ITeacher | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchTeacher = async () => {
      if (!id) return;
      setLoading(true);
      const data = await teacherService.getById(id);
      setTeacher(data || null);
      setLoading(false);
    };
    fetchTeacher();
  }, [id]);

  if (loading) {
    return (
      <div className="container-custom py-12">
        <LoadingSpinner text="Cargando perfil del profesor..." />
      </div>
    );
  }

  if (!teacher) {
    return (
      <div className="container-custom py-12 text-center">
        <div className="text-5xl mb-4">😕</div>
        <h1 className="text-2xl font-bold text-gray-900 mb-2">Profesor no encontrado</h1>
        <p className="text-gray-600 mb-6">
          El profesor que buscas no existe o ha sido eliminado.
        </p>
        <Link to="/profesores" className="btn btn-primary">
          Ver todos los profesores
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
              <div className="relative inline-block mx-auto">
                <img
                  src={teacher.avatar}
                  alt={teacher.name}
                  className="w-32 h-32 rounded-full border-4 border-white shadow-lg mx-auto"
                />
                {teacher.isOnline && (
                  <span className="absolute bottom-2 right-2 w-5 h-5 bg-green-500 border-2 border-white rounded-full" />
                )}
              </div>
              <h1 className="text-2xl font-bold text-gray-900 mt-4">{teacher.name}</h1>
              <p className="text-gray-500 mt-1">📍 {teacher.location}</p>

              {/* Rating */}
              <div className="flex items-center justify-center mt-4">
                <span className="text-yellow-400 text-xl">⭐</span>
                <span className="text-xl font-bold ml-1">{teacher.rating.toFixed(1)}</span>
                <span className="text-gray-500 ml-2">({teacher.reviewCount} reseñas)</span>
              </div>

              {/* Price */}
              <div className="mt-4 p-4 bg-gray-50 rounded-lg">
                <span className="text-3xl font-bold text-primary-600">{teacher.hourlyRate}€</span>
                <span className="text-gray-500">/hora</span>
              </div>

              {/* CTA */}
              <button className="btn btn-primary w-full mt-4">
                Reservar clase
              </button>
              <button className="btn btn-outline w-full mt-2">
                Enviar mensaje
              </button>
            </div>

            {/* Languages */}
            <div className="card mt-4">
              <h3 className="font-semibold text-gray-900 mb-3">Idiomas</h3>
              <div className="flex flex-wrap gap-2">
                {teacher.languages.map((lang) => (
                  <span
                    key={lang}
                    className="px-3 py-1 bg-gray-100 text-gray-700 rounded-full text-sm"
                  >
                    {lang}
                  </span>
                ))}
              </div>
            </div>
          </div>

          {/* Main Content */}
          <div className="lg:col-span-2 space-y-6">
            {/* About */}
            <div className="card">
              <h2 className="text-xl font-semibold text-gray-900 mb-4">Sobre mí</h2>
              <p className="text-gray-600 leading-relaxed">{teacher.bio}</p>

              {/* Stats */}
              <div className="grid grid-cols-2 gap-4 mt-6 pt-6 border-t">
                <div>
                  <span className="text-2xl font-bold text-primary-600">
                    {teacher.experience}
                  </span>
                  <span className="text-gray-600 ml-1">años de experiencia</span>
                </div>
                <div>
                  <span className="text-2xl font-bold text-primary-600">
                    {teacher.reviewCount}
                  </span>
                  <span className="text-gray-600 ml-1">clases completadas</span>
                </div>
              </div>
            </div>

            {/* Subjects */}
            <div className="card">
              <h2 className="text-xl font-semibold text-gray-900 mb-4">Materias que enseño</h2>
              <div className="flex flex-wrap gap-2">
                {teacher.subjects.map((subject) => (
                  <span
                    key={subject}
                    className="px-4 py-2 bg-primary-100 text-primary-700 rounded-lg font-medium"
                  >
                    {subject}
                  </span>
                ))}
              </div>
            </div>

            {/* Education */}
            <div className="card">
              <h2 className="text-xl font-semibold text-gray-900 mb-4">Educación</h2>
              <div className="flex items-start space-x-3">
                <span className="text-2xl">🎓</span>
                <div>
                  <p className="font-medium text-gray-900">{teacher.education}</p>
                </div>
              </div>
            </div>

            {/* Availability */}
            <div className="card">
              <h2 className="text-xl font-semibold text-gray-900 mb-4">Disponibilidad</h2>
              <div className="grid gap-3">
                {teacher.availability.map((slot, index) => (
                  <div
                    key={index}
                    className="flex justify-between items-center p-3 bg-gray-50 rounded-lg"
                  >
                    <span className="font-medium text-gray-900">{slot.day}</span>
                    <span className="text-gray-600">
                      {slot.startTime} - {slot.endTime}
                    </span>
                  </div>
                ))}
              </div>
            </div>

            {/* Reviews Placeholder */}
            <div className="card">
              <div className="flex justify-between items-center mb-4">
                <h2 className="text-xl font-semibold text-gray-900">Reseñas</h2>
                <span className="text-primary-600 font-medium">
                  {teacher.reviewCount} reseñas
                </span>
              </div>
              <div className="space-y-4">
                {/* Sample reviews */}
                {[
                  {
                    name: 'Juan García',
                    rating: 5,
                    comment: 'Excelente profesor, muy paciente y explica de forma muy clara.',
                    date: 'Hace 2 días',
                  },
                  {
                    name: 'María López',
                    rating: 5,
                    comment: 'Me ayudó mucho a preparar mi examen. Muy recomendable.',
                    date: 'Hace 1 semana',
                  },
                  {
                    name: 'Carlos Ruiz',
                    rating: 4,
                    comment: 'Muy buen profesor, las clases son dinámicas y entretenidas.',
                    date: 'Hace 2 semanas',
                  },
                ].map((review, index) => (
                  <div key={index} className="pb-4 border-b last:border-0 last:pb-0">
                    <div className="flex justify-between items-start">
                      <div className="flex items-center space-x-3">
                        <div className="w-10 h-10 bg-primary-100 rounded-full flex items-center justify-center">
                          <span className="text-primary-600 font-semibold">
                            {review.name[0]}
                          </span>
                        </div>
                        <div>
                          <p className="font-medium text-gray-900">{review.name}</p>
                          <div className="flex items-center">
                            {[...Array(review.rating)].map((_, i) => (
                              <span key={i} className="text-yellow-400 text-sm">
                                ⭐
                              </span>
                            ))}
                          </div>
                        </div>
                      </div>
                      <span className="text-sm text-gray-500">{review.date}</span>
                    </div>
                    <p className="text-gray-600 mt-2 ml-13">{review.comment}</p>
                  </div>
                ))}
              </div>
              <button className="btn btn-outline w-full mt-4">Ver todas las reseñas</button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

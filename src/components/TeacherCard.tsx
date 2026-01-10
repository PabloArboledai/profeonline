import React from 'react';
import { Link } from 'react-router-dom';
import { ITeacher } from '../types';

interface TeacherCardProps {
  teacher: ITeacher;
}

export const TeacherCard: React.FC<TeacherCardProps> = ({ teacher }) => {
  return (
    <Link to={`/profesores/${teacher.id}`} className="block">
      <div className="card group cursor-pointer">
        <div className="flex items-start space-x-4">
          {/* Avatar */}
          <div className="relative">
            <img
              src={teacher.avatar}
              alt={teacher.name}
              className="w-20 h-20 rounded-full object-cover border-2 border-gray-100"
            />
            {teacher.isOnline && (
              <span className="absolute bottom-1 right-1 w-4 h-4 bg-green-500 border-2 border-white rounded-full" />
            )}
          </div>

          {/* Info */}
          <div className="flex-1 min-w-0">
            <h3 className="text-lg font-semibold text-gray-900 group-hover:text-primary-600 transition-colors">
              {teacher.name}
            </h3>
            <p className="text-sm text-gray-500 mt-1">{teacher.location}</p>

            {/* Materias */}
            <div className="flex flex-wrap gap-1 mt-2">
              {teacher.subjects.slice(0, 3).map((subject) => (
                <span
                  key={subject}
                  className="inline-block px-2 py-0.5 bg-primary-100 text-primary-700 text-xs rounded-full"
                >
                  {subject}
                </span>
              ))}
              {teacher.subjects.length > 3 && (
                <span className="inline-block px-2 py-0.5 bg-gray-100 text-gray-600 text-xs rounded-full">
                  +{teacher.subjects.length - 3}
                </span>
              )}
            </div>
          </div>
        </div>

        {/* Bio */}
        <p className="text-sm text-gray-600 mt-4 line-clamp-2">{teacher.bio}</p>

        {/* Footer */}
        <div className="flex items-center justify-between mt-4 pt-4 border-t border-gray-100">
          {/* Rating */}
          <div className="flex items-center space-x-1">
            <span className="text-yellow-400">⭐</span>
            <span className="font-semibold text-gray-900">{teacher.rating.toFixed(1)}</span>
            <span className="text-sm text-gray-500">({teacher.reviewCount} reseñas)</span>
          </div>

          {/* Price */}
          <div className="text-right">
            <span className="text-xl font-bold text-primary-600">{teacher.hourlyRate}€</span>
            <span className="text-sm text-gray-500">/hora</span>
          </div>
        </div>
      </div>
    </Link>
  );
};

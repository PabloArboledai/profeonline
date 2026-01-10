import React from 'react';
import { ISubject } from '../types';

interface SubjectCardProps {
  subject: ISubject;
  onClick?: () => void;
}

export const SubjectCard: React.FC<SubjectCardProps> = ({ subject, onClick }) => {
  return (
    <button
      onClick={onClick}
      className="card text-center hover:border-primary-300 border-2 border-transparent transition-all group"
    >
      <div className="text-4xl mb-3 group-hover:scale-110 transition-transform">
        {subject.icon}
      </div>
      <h3 className="font-semibold text-gray-900 group-hover:text-primary-600 transition-colors">
        {subject.name}
      </h3>
      <p className="text-sm text-gray-500 mt-1">{subject.category}</p>
    </button>
  );
};

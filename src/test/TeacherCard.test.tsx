import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import { TeacherCard } from '../components/TeacherCard';
import { ITeacher } from '../types';

const mockTeacher: ITeacher = {
  id: '1',
  name: 'María García',
  email: 'maria@test.com',
  avatar: 'https://example.com/avatar.jpg',
  bio: 'Profesora de matemáticas con experiencia',
  subjects: ['Matemáticas', 'Física'],
  hourlyRate: 25,
  rating: 4.9,
  reviewCount: 50,
  experience: 10,
  education: 'Licenciatura en Matemáticas',
  languages: ['Español', 'Inglés'],
  availability: [{ day: 'Lunes', startTime: '09:00', endTime: '17:00' }],
  location: 'Madrid, España',
  isOnline: true,
};

describe('TeacherCard', () => {
  it('renders teacher name', () => {
    render(
      <BrowserRouter>
        <TeacherCard teacher={mockTeacher} />
      </BrowserRouter>
    );
    expect(screen.getByText('María García')).toBeInTheDocument();
  });

  it('renders teacher rating', () => {
    render(
      <BrowserRouter>
        <TeacherCard teacher={mockTeacher} />
      </BrowserRouter>
    );
    expect(screen.getByText('4.9')).toBeInTheDocument();
    expect(screen.getByText('(50 reseñas)')).toBeInTheDocument();
  });

  it('renders teacher price', () => {
    render(
      <BrowserRouter>
        <TeacherCard teacher={mockTeacher} />
      </BrowserRouter>
    );
    expect(screen.getByText('25€')).toBeInTheDocument();
    expect(screen.getByText('/hora')).toBeInTheDocument();
  });

  it('renders teacher subjects', () => {
    render(
      <BrowserRouter>
        <TeacherCard teacher={mockTeacher} />
      </BrowserRouter>
    );
    expect(screen.getByText('Matemáticas')).toBeInTheDocument();
    expect(screen.getByText('Física')).toBeInTheDocument();
  });

  it('renders teacher location', () => {
    render(
      <BrowserRouter>
        <TeacherCard teacher={mockTeacher} />
      </BrowserRouter>
    );
    expect(screen.getByText('Madrid, España')).toBeInTheDocument();
  });
});

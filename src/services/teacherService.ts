import { ITeacher } from '../types';
import { mockTeachers } from './mockData';

export interface TeacherFilters {
  subject?: string;
  minPrice?: number;
  maxPrice?: number;
  minRating?: number;
  search?: string;
}

export const teacherService = {
  getAll: async (): Promise<ITeacher[]> => {
    // Simular delay de API
    await new Promise((resolve) => setTimeout(resolve, 300));
    return mockTeachers;
  },

  getById: async (id: string): Promise<ITeacher | undefined> => {
    await new Promise((resolve) => setTimeout(resolve, 200));
    return mockTeachers.find((teacher) => teacher.id === id);
  },

  search: async (filters: TeacherFilters): Promise<ITeacher[]> => {
    await new Promise((resolve) => setTimeout(resolve, 300));

    let results = [...mockTeachers];

    if (filters.search) {
      const searchLower = filters.search.toLowerCase();
      results = results.filter(
        (teacher) =>
          teacher.name.toLowerCase().includes(searchLower) ||
          teacher.subjects.some((subject) => subject.toLowerCase().includes(searchLower)) ||
          teacher.bio.toLowerCase().includes(searchLower)
      );
    }

    if (filters.subject) {
      results = results.filter((teacher) =>
        teacher.subjects.some((s) => s.toLowerCase().includes(filters.subject!.toLowerCase()))
      );
    }

    if (filters.minPrice !== undefined) {
      results = results.filter((teacher) => teacher.hourlyRate >= filters.minPrice!);
    }

    if (filters.maxPrice !== undefined) {
      results = results.filter((teacher) => teacher.hourlyRate <= filters.maxPrice!);
    }

    if (filters.minRating !== undefined) {
      results = results.filter((teacher) => teacher.rating >= filters.minRating!);
    }

    return results;
  },

  getBySubject: async (subject: string): Promise<ITeacher[]> => {
    await new Promise((resolve) => setTimeout(resolve, 200));
    return mockTeachers.filter((teacher) =>
      teacher.subjects.some((s) => s.toLowerCase().includes(subject.toLowerCase()))
    );
  },

  getTopRated: async (limit: number = 3): Promise<ITeacher[]> => {
    await new Promise((resolve) => setTimeout(resolve, 200));
    return [...mockTeachers].sort((a, b) => b.rating - a.rating).slice(0, limit);
  },
};

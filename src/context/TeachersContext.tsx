import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { ITeacher } from '../types';
import { teacherService, TeacherFilters } from '../services/teacherService';

interface TeachersContextType {
  teachers: ITeacher[];
  loading: boolean;
  error: string | null;
  filters: TeacherFilters;
  setFilters: (filters: TeacherFilters) => void;
  searchTeachers: (filters: TeacherFilters) => Promise<void>;
  getTeacherById: (id: string) => ITeacher | undefined;
  refreshTeachers: () => Promise<void>;
}

const TeachersContext = createContext<TeachersContextType | undefined>(undefined);

interface TeachersProviderProps {
  children: ReactNode;
}

export const TeachersProvider: React.FC<TeachersProviderProps> = ({ children }) => {
  const [teachers, setTeachers] = useState<ITeacher[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [filters, setFilters] = useState<TeacherFilters>({});

  const fetchTeachers = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await teacherService.getAll();
      setTeachers(data);
    } catch (err) {
      setError('Error al cargar los profesores');
    } finally {
      setLoading(false);
    }
  };

  const searchTeachers = async (searchFilters: TeacherFilters) => {
    try {
      setLoading(true);
      setError(null);
      const data = await teacherService.search(searchFilters);
      setTeachers(data);
      setFilters(searchFilters);
    } catch (err) {
      setError('Error en la búsqueda');
    } finally {
      setLoading(false);
    }
  };

  const getTeacherById = (id: string): ITeacher | undefined => {
    return teachers.find((teacher) => teacher.id === id);
  };

  const refreshTeachers = async () => {
    await fetchTeachers();
  };

  useEffect(() => {
    fetchTeachers();
  }, []);

  return (
    <TeachersContext.Provider
      value={{
        teachers,
        loading,
        error,
        filters,
        setFilters,
        searchTeachers,
        getTeacherById,
        refreshTeachers,
      }}
    >
      {children}
    </TeachersContext.Provider>
  );
};

// eslint-disable-next-line react-refresh/only-export-components
export const useTeachers = (): TeachersContextType => {
  const context = useContext(TeachersContext);
  if (context === undefined) {
    throw new Error('useTeachers must be used within a TeachersProvider');
  }
  return context;
};

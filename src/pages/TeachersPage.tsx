import React, { useState } from 'react';
import { useTeachers } from '../context/TeachersContext';
import { SearchBar, TeacherCard, LoadingSpinner } from '../components';
import { TeacherFilters } from '../services/teacherService';

export const TeachersPage: React.FC = () => {
  const { teachers, loading, error, searchTeachers, filters } = useTeachers();
  const [localFilters, setLocalFilters] = useState<TeacherFilters>(filters);

  const handleSearch = (query: string) => {
    const newFilters = { ...localFilters, search: query };
    setLocalFilters(newFilters);
    searchTeachers(newFilters);
  };

  const handleFilterChange = (key: keyof TeacherFilters, value: string | number | undefined) => {
    const newFilters = { ...localFilters, [key]: value || undefined };
    setLocalFilters(newFilters);
    searchTeachers(newFilters);
  };

  const clearFilters = () => {
    setLocalFilters({});
    searchTeachers({});
  };

  const hasActiveFilters = Object.values(localFilters).some((v) => v !== undefined && v !== '');

  return (
    <div className="bg-gray-50 min-h-screen">
      {/* Header */}
      <div className="bg-white shadow-sm">
        <div className="container-custom py-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">Encuentra tu profesor</h1>
          <p className="text-gray-600">
            Explora nuestra comunidad de profesores cualificados
          </p>
        </div>
      </div>

      <div className="container-custom py-8">
        <div className="grid lg:grid-cols-4 gap-8">
          {/* Filters Sidebar */}
          <div className="lg:col-span-1">
            <div className="card sticky top-20">
              <div className="flex justify-between items-center mb-4">
                <h2 className="text-lg font-semibold">Filtros</h2>
                {hasActiveFilters && (
                  <button
                    onClick={clearFilters}
                    className="text-sm text-primary-600 hover:text-primary-700"
                  >
                    Limpiar
                  </button>
                )}
              </div>

              {/* Search */}
              <div className="mb-6">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Buscar
                </label>
                <SearchBar
                  onSearch={handleSearch}
                  placeholder="Nombre o materia..."
                />
              </div>

              {/* Subject Filter */}
              <div className="mb-6">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Materia
                </label>
                <select
                  value={localFilters.subject || ''}
                  onChange={(e) => handleFilterChange('subject', e.target.value)}
                  className="input"
                >
                  <option value="">Todas las materias</option>
                  <option value="matematicas">Matemáticas</option>
                  <option value="fisica">Física</option>
                  <option value="quimica">Química</option>
                  <option value="ingles">Inglés</option>
                  <option value="programacion">Programación</option>
                  <option value="piano">Piano</option>
                  <option value="historia">Historia</option>
                </select>
              </div>

              {/* Price Range */}
              <div className="mb-6">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Precio máximo por hora
                </label>
                <input
                  type="range"
                  min="10"
                  max="50"
                  step="5"
                  value={localFilters.maxPrice || 50}
                  onChange={(e) => handleFilterChange('maxPrice', parseInt(e.target.value))}
                  className="w-full"
                />
                <div className="flex justify-between text-sm text-gray-500 mt-1">
                  <span>10€</span>
                  <span className="font-medium text-primary-600">
                    {localFilters.maxPrice || 50}€
                  </span>
                  <span>50€</span>
                </div>
              </div>

              {/* Rating Filter */}
              <div className="mb-6">
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Calificación mínima
                </label>
                <div className="flex gap-2">
                  {[4, 4.5, 4.8].map((rating) => (
                    <button
                      key={rating}
                      onClick={() =>
                        handleFilterChange(
                          'minRating',
                          localFilters.minRating === rating ? undefined : rating
                        )
                      }
                      className={`flex items-center px-3 py-2 rounded-lg text-sm transition-colors ${
                        localFilters.minRating === rating
                          ? 'bg-primary-100 text-primary-700 border border-primary-300'
                          : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                      }`}
                    >
                      ⭐ {rating}+
                    </button>
                  ))}
                </div>
              </div>
            </div>
          </div>

          {/* Results */}
          <div className="lg:col-span-3">
            {/* Results Count */}
            <div className="flex justify-between items-center mb-6">
              <p className="text-gray-600">
                {loading ? 'Buscando...' : `${teachers.length} profesores encontrados`}
              </p>
              <select className="input w-auto">
                <option value="relevance">Más relevantes</option>
                <option value="rating">Mejor valorados</option>
                <option value="price_low">Precio: menor a mayor</option>
                <option value="price_high">Precio: mayor a menor</option>
              </select>
            </div>

            {/* Error Message */}
            {error && (
              <div className="bg-red-50 text-red-600 p-4 rounded-lg mb-6">
                {error}
              </div>
            )}

            {/* Loading */}
            {loading && <LoadingSpinner text="Buscando profesores..." />}

            {/* Results Grid */}
            {!loading && teachers.length > 0 && (
              <div className="grid md:grid-cols-2 gap-6">
                {teachers.map((teacher) => (
                  <TeacherCard key={teacher.id} teacher={teacher} />
                ))}
              </div>
            )}

            {/* No Results */}
            {!loading && teachers.length === 0 && (
              <div className="text-center py-12">
                <div className="text-5xl mb-4">🔍</div>
                <h3 className="text-xl font-semibold text-gray-900 mb-2">
                  No se encontraron profesores
                </h3>
                <p className="text-gray-600 mb-4">
                  Intenta ajustar los filtros o buscar con otros términos
                </p>
                <button onClick={clearFilters} className="btn btn-primary">
                  Limpiar filtros
                </button>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

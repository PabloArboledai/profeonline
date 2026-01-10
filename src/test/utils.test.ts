import { describe, it, expect } from 'vitest';
import {
  formatCurrency,
  formatDate,
  truncateText,
  getInitials,
  calculateAverageRating,
} from '../utils';

describe('Utils', () => {
  describe('formatCurrency', () => {
    it('formats currency correctly in EUR', () => {
      const result = formatCurrency(25);
      expect(result).toContain('25');
      expect(result).toContain('€');
    });
  });

  describe('formatDate', () => {
    it('formats date in Spanish format', () => {
      const result = formatDate('2024-01-15');
      expect(result).toContain('enero');
      expect(result).toContain('2024');
    });
  });

  describe('truncateText', () => {
    it('truncates long text', () => {
      const text = 'Este es un texto muy largo que debería ser truncado';
      const result = truncateText(text, 20);
      expect(result).toHaveLength(23); // 20 chars + '...'
      expect(result).toContain('...');
    });

    it('does not truncate short text', () => {
      const text = 'Texto corto';
      const result = truncateText(text, 20);
      expect(result).toBe(text);
    });
  });

  describe('getInitials', () => {
    it('returns initials from full name', () => {
      expect(getInitials('María García')).toBe('MG');
      expect(getInitials('Juan Carlos López')).toBe('JC');
    });

    it('returns single initial for single name', () => {
      expect(getInitials('María')).toBe('M');
    });
  });

  describe('calculateAverageRating', () => {
    it('calculates average correctly', () => {
      expect(calculateAverageRating([5, 4, 5, 4, 5])).toBe(4.6);
      expect(calculateAverageRating([5, 5, 5])).toBe(5);
    });

    it('returns 0 for empty array', () => {
      expect(calculateAverageRating([])).toBe(0);
    });
  });
});

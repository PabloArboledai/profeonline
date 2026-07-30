import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import App from '../App';

describe('App', () => {
  it('renders the application without crashing', () => {
    render(
      <BrowserRouter>
        <App />
      </BrowserRouter>
    );
    expect(document.body).toBeTruthy();
  });

  it('renders the header with navigation links', () => {
    render(
      <BrowserRouter>
        <App />
      </BrowserRouter>
    );
    const profeOnlineElements = screen.getAllByText('ProfeOnline');
    expect(profeOnlineElements.length).toBeGreaterThan(0);
  });
});

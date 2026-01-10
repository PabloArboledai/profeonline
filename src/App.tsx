import { Routes, Route } from 'react-router-dom';
import { TeachersProvider } from './context/TeachersContext';
import { Layout } from './components/Layout';
import { HomePage } from './pages/HomePage';
import { TeachersPage } from './pages/TeachersPage';
import { TeacherDetailPage } from './pages/TeacherDetailPage';
import { AboutPage } from './pages/AboutPage';
import { ContactPage } from './pages/ContactPage';

function App() {
  return (
    <TeachersProvider>
      <Layout>
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/profesores" element={<TeachersPage />} />
          <Route path="/profesores/:id" element={<TeacherDetailPage />} />
          <Route path="/sobre-nosotros" element={<AboutPage />} />
          <Route path="/contacto" element={<ContactPage />} />
        </Routes>
      </Layout>
    </TeachersProvider>
  );
}

export default App;

import { Routes, Route } from 'react-router-dom';
import { AgentsProvider } from './context/AgentsContext';
import { Layout } from './components/Layout';
import { HomePage } from './pages/HomePage';
import { AgentsPage } from './pages/AgentsPage';
import { AgentDetailPage } from './pages/AgentDetailPage';
import { DocumentationPage } from './pages/DocumentationPage';
import { ContactPage } from './pages/ContactPage';

function App() {
  return (
    <AgentsProvider>
      <Layout>
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/agentes" element={<AgentsPage />} />
          <Route path="/agentes/:id" element={<AgentDetailPage />} />
          <Route path="/documentacion" element={<DocumentationPage />} />
          <Route path="/contacto" element={<ContactPage />} />
        </Routes>
      </Layout>
    </AgentsProvider>
  );
}

export default App;

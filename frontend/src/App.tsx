import { BrowserRouter, Routes, Route } from 'react-router-dom';
import Layout from './components/Layout';
import Dashboard from './pages/Dashboard';
import UploadAnalyze from './pages/UploadAnalyze';
import LiveMonitoring from './pages/LiveMonitoring';
import Violations from './pages/Violations';
import EvidenceViewer from './pages/EvidenceViewer';
import Analytics from './pages/Analytics';
import SystemStatus from './pages/SystemStatus';
import ModelHealth from './pages/ModelHealth';

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<Dashboard />} />
          <Route path="upload" element={<UploadAnalyze />} />
          <Route path="live" element={<LiveMonitoring />} />
          <Route path="violations" element={<Violations />} />
          <Route path="evidence" element={<EvidenceViewer />} />
          <Route path="analytics" element={<Analytics />} />
          <Route path="system" element={<SystemStatus />} />
          <Route path="models" element={<ModelHealth />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

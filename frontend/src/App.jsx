import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import LandingPage from "./pages/LandingPage.jsx";
import DashboardPage from "./pages/DashboardPage.jsx";
import ChatInterfacePage from "./pages/ChatInterfacePage.jsx";
import UploadDocumentsPage from "./pages/UploadDocumentsPage.jsx";
import SettingsPage from "./pages/SettingsPage.jsx";
import LoginPage from "./pages/LoginPage.jsx";
import SignupPage from "./pages/SignupPage.jsx";

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/landingpage" element={<LandingPage />} />
        <Route path="/landingpage.html" element={<LandingPage />} />
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route path="/dashboard.html" element={<DashboardPage />} />
        <Route path="/chat-interface" element={<ChatInterfacePage />} />
        <Route path="/chat-interface.html" element={<ChatInterfacePage />} />
        <Route path="/upload-documents" element={<UploadDocumentsPage />} />
        <Route path="/upload-documents.html" element={<UploadDocumentsPage />} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/signup" element={<SignupPage />} />
        <Route path="/settings" element={<SettingsPage />} />
        <Route path="/settings.html" element={<SettingsPage />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;

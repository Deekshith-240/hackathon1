import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import LandingPage from './pages/LandingPage';
import Login from './pages/Login';
import Signup from './pages/Signup';
import DoctorBooking from './pages/DoctorBooking';
import AiDiagnostic from './pages/AiDiagnostic';
import PatientDashboard from './pages/PatientDashboard';
import Vitals from './pages/Vitals';
import { AuthProvider } from './contexts/AuthContext';
import Navbar from './components/Navbar';

export default function App() {
  const RequireAuth = ({ children }) => {
    const isAuthenticated = localStorage.getItem('token');
    if (!isAuthenticated) {
      return <Navigate to="/login" replace />;
    }
    return children;
  };

  return (
    <BrowserRouter future={{ v7_startTransition: true, v7_relativeSplatPath: true }}>
      <AuthProvider>
        <Navbar />
        <Routes>
          <Route path="/" element={<LandingPage />} />
          <Route path="/login" element={<Login />} />
          <Route path="/signup" element={<Signup />} />
          <Route
            path="/booking"
            element={(
              <RequireAuth>
                <DoctorBooking />
              </RequireAuth>
            )}
          />
          <Route
            path="/vitals"
            element={(
              <RequireAuth>
                <Vitals />
              </RequireAuth>
            )}
          />
          <Route path="/diagnostic" element={<AiDiagnostic />} />
          <Route
            path="/dashboard"
            element={(
              <RequireAuth>
                <PatientDashboard />
              </RequireAuth>
            )}
          />
          <Route path="*" element={<Navigate to="/" />} />
        </Routes>
      </AuthProvider>
    </BrowserRouter>
  );
}

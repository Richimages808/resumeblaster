import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import MainLayout from './layouts/MainLayout';
import ProtectedRoute from './components/ProtectedRoute';

// Pages
import Login from './pages/Login';
import Signup from './pages/Signup';
import AdminDashboard from './pages/AdminDashboard';
import Explore from './pages/Explore';
import Jobs from './pages/Jobs';
import Messages from './pages/Messages';
import Alerts from './pages/Alerts';
import Profile from './pages/Profile';
import Settings from './pages/Settings';
import Payments from './pages/Payments';
import Splash from './pages/Splash';
import Terms from './pages/Terms';
import RequestAccount from './pages/RequestAccount';
import VerifyEmail from './pages/VerifyEmail';
import Onboarding from './pages/Onboarding';
import SOSSelection from './pages/SOSSelection';
import ClientSignup from './pages/ClientSignup';
import ClientOnboarding from './pages/ClientOnboarding';

function App() {
  return (
    <Router>
      <AuthProvider>
        <Routes>
          <Route path="/" element={<Splash />} />
          <Route path="/login" element={<Login />} />
          <Route path="/signup" element={<Navigate to="/request-account" replace />} />
          <Route path="/request-account" element={<RequestAccount />} />
          <Route path="/verify-email" element={<VerifyEmail />} />
          <Route path="/onboarding" element={<Onboarding />} />
          <Route path="/sos/:sosId" element={<SOSSelection />} />
          <Route path="/client-signup" element={<ClientSignup />} />
          <Route path="/client-onboarding" element={<ProtectedRoute><ClientOnboarding /></ProtectedRoute>} />
          <Route path="/admin" element={<ProtectedRoute><AdminDashboard /></ProtectedRoute>} />

          {/* Protected App Routes */}
          <Route element={<ProtectedRoute><MainLayout /></ProtectedRoute>}>
            <Route path="/explore" element={<Explore />} />
            <Route path="/jobs" element={<Jobs />} />
            <Route path="/messages" element={<Messages />} />
            <Route path="/alerts" element={<Alerts />} />
            <Route path="/profile" element={<Profile />} />
            <Route path="/settings" element={<Settings />} />
            <Route path="/payments" element={<Payments />} />
            <Route path="/terms" element={<Terms />} />
          </Route>
        </Routes>
      </AuthProvider>
    </Router>
  );
}

export default App;

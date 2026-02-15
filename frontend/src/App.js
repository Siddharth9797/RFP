import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import { ProtectedRoute } from './components/ProtectedRoute';
import { Login } from './pages/Login';
import { Register } from './pages/Register';
import { Dashboard } from './pages/Dashboard';
import { UploadRFP } from './pages/UploadRFP';
import { RFPList } from './pages/RFPList';
import { RFPDetail } from './pages/RFPDetail';
import { ProposalViewer } from './pages/ProposalViewer';
import { Toaster } from './components/ui/sonner';

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<Navigate to="/dashboard" replace />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          
          <Route
            path="/dashboard"
            element={
              <ProtectedRoute>
                <Dashboard />
              </ProtectedRoute>
            }
          />
          <Route
            path="/upload"
            element={
              <ProtectedRoute>
                <UploadRFP />
              </ProtectedRoute>
            }
          />
          <Route
            path="/rfps"
            element={
              <ProtectedRoute>
                <RFPList />
              </ProtectedRoute>
            }
          />
          <Route
            path="/rfp/:id"
            element={
              <ProtectedRoute>
                <RFPDetail />
              </ProtectedRoute>
            }
          />
          <Route
            path="/proposal/:id"
            element={
              <ProtectedRoute>
                <ProposalViewer />
              </ProtectedRoute>
            }
          />
        </Routes>
        <Toaster position="top-right" />
      </BrowserRouter>
    </AuthProvider>
  );
}

export default App;
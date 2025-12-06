import React, { useState, useEffect } from 'react';
import LoginPage from './pages/LoginPage';
import SignupPage from './pages/SignupPage';
import OtpVerifyPage from './pages/OtpVerifyPage';
import Dashboard from './pages/Dashboard';
import HRDashboard from './pages/HRDashboard';
import ManagerDashboard from './pages/ManagerDashboard';
import DepartmentHeadDashboard from './pages/DepartmentHeadDashboard';
import EmployeeDashboard from './pages/EmployeeDashboard';
import EmployeeProfile from './pages/EmployeeProfile';
import ForgotPasswordPage from './pages/ForgotPasswordPage';
import ResetPasswordPage from './pages/ResetPasswordPage';

function App() {
  const [page, setPage] = useState(() => {
    return localStorage.getItem('currentPage') || 'login';
  });
  const [user, setUser] = useState(() => {
    const saved = localStorage.getItem('user');
    return saved ? JSON.parse(saved) : null;
  });
  const [token, setToken] = useState(() => {
    const saved = localStorage.getItem('token');
    return saved ? JSON.parse(saved) : null;
  });
  const [signupEmail, setSignupEmail] = useState(() => {
    return localStorage.getItem('signupEmail') || '';
  });
  const [forgotEmail, setForgotEmail] = useState(() => {
    return localStorage.getItem('forgotEmail') || '';
  });
  const [resetHashId, setResetHashId] = useState(() => {
    return localStorage.getItem('resetHashId') || '';
  });
  const [selectedEmployee, setSelectedEmployee] = useState(() => {
    const saved = localStorage.getItem('selectedEmployee');
    return saved ? JSON.parse(saved) : null;
  });

  // Persist state changes to localStorage
  useEffect(() => {
    localStorage.setItem('currentPage', page);
  }, [page]);

  useEffect(() => {
    if (user) {
      localStorage.setItem('user', JSON.stringify(user));
    } else {
      localStorage.removeItem('user');
    }
  }, [user]);

  useEffect(() => {
    if (token) {
      localStorage.setItem('token', JSON.stringify(token));
    } else {
      localStorage.removeItem('token');
    }
  }, [token]);

  useEffect(() => {
    localStorage.setItem('signupEmail', signupEmail);
  }, [signupEmail]);

  useEffect(() => {
    localStorage.setItem('forgotEmail', forgotEmail);
  }, [forgotEmail]);

  useEffect(() => {
    localStorage.setItem('resetHashId', resetHashId);
  }, [resetHashId]);

  useEffect(() => {
    if (selectedEmployee) {
      localStorage.setItem('selectedEmployee', JSON.stringify(selectedEmployee));
    } else {
      localStorage.removeItem('selectedEmployee');
    }
  }, [selectedEmployee]);

  const handleLoginSuccess = (userData, tokenData) => {
    setUser(userData);
    setToken(tokenData);
    setPage('dashboard');
  };

  const handleSignupSuccess = (email) => {
    console.log('Signup success, email:', email);
    setSignupEmail(email);
    setPage('otp');
    console.log('Page set to:', 'otp');
  };

  const handleOtpSuccess = (userData, tokenData) => {
    setUser(userData);
    setToken(tokenData);
    setPage('dashboard');
  };

  const handleLogout = () => {
    setUser(null);
    setToken(null);
    setSignupEmail('');
    setForgotEmail('');
    setResetHashId('');
    localStorage.clear();
    setPage('login');
  };

  const handleForgotOtpSent = (email) => {
    setForgotEmail(email);
    setPage('forgot-otp');
  };

  const handleForgotOtpVerified = (hashId) => {
    // OTP verification handled in OtpVerifyPage, it will redirect to login
    setForgotEmail('');
    setResetHashId('');
    setPage('login');
  };

  const handlePasswordResetSuccess = () => {
    setForgotEmail('');
    setResetHashId('');
    setPage('login');
  };

  const handleViewProfile = (employee) => {
    setSelectedEmployee(employee);
    setPage('employee-profile');
  };

  const handleBackToDashboard = () => {
    setSelectedEmployee(null);
    setPage('dashboard');
  };

  const renderPage = () => {
    switch (page) {
      case 'signup':
        return <SignupPage onSignupSuccess={handleSignupSuccess} onNavigate={setPage} />;
      case 'otp':
        if (!signupEmail) {
          console.warn('OTP page rendered but signupEmail is empty');
          // If email is missing, try to get it from localStorage
          const storedEmail = localStorage.getItem('signupEmail');
          if (storedEmail) {
            setSignupEmail(storedEmail);
            return <OtpVerifyPage email={storedEmail} onOtpSuccess={handleOtpSuccess} onNavigate={setPage} />;
          }
          // If still no email, redirect to signup
          return <SignupPage onSignupSuccess={handleSignupSuccess} onNavigate={setPage} />;
        }
        return <OtpVerifyPage email={signupEmail} onOtpSuccess={handleOtpSuccess} onNavigate={setPage} />;
      case 'dashboard':
        // Check user role and show appropriate dashboard
        if (user?.role === 'hr' || user?.role === 'admin') {
          return <HRDashboard user={user} token={token} onLogout={handleLogout} onViewProfile={handleViewProfile} />;
        } else if (user?.role === 'manager') {
          return <ManagerDashboard user={user} token={token} onLogout={handleLogout} onViewProfile={handleViewProfile} />;
        } else if (user?.role === 'department_head') {
          return <DepartmentHeadDashboard user={user} token={token} onLogout={handleLogout} onViewProfile={handleViewProfile} />;
        } else if (user?.role === 'employee') {
          return <EmployeeDashboard user={user} token={token} onLogout={handleLogout} />;
        }
        return <Dashboard user={user} token={token} onLogout={handleLogout} />;
      case 'employee-profile':
        // Hide logout button if viewing someone else's profile (from HR dashboard)
        const isViewingOwnProfile = selectedEmployee?.id === user?.id;
        return <EmployeeProfile employee={selectedEmployee} onBack={handleBackToDashboard} onLogout={handleLogout} token={token} showLogout={isViewingOwnProfile} />;
      case 'forgot-password':
        return <ForgotPasswordPage onOtpSent={handleForgotOtpSent} onNavigate={setPage} />;
      case 'forgot-otp':
        return <OtpVerifyPage email={forgotEmail} type="forgot_password" onOtpSuccess={handlePasswordResetSuccess} onNavigate={setPage} />;
      case 'reset-password':
        return <ResetPasswordPage hashId={resetHashId} onSuccess={handlePasswordResetSuccess} onNavigate={setPage} />;
      case 'login':
      default:
        return <LoginPage onLoginSuccess={handleLoginSuccess} onNavigate={setPage} />;
    }
  };

  return (
    <div className="min-h-screen">
      {renderPage()}
      </div>
  );
}

export default App;

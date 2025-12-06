import React, { useState } from 'react';
import { MdEmail, MdLock, MdPeople } from 'react-icons/md';
import { authAPI, userAPI } from '../services/api';
import GlassCard from '../components/GlassCard';
import Input from '../components/Input';
import Button from '../components/Button';
import Select from '../components/Select';

const LoginPage = ({ onLoginSuccess, onNavigate }) => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [role, setRole] = useState('employee');
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    console.log('Attempting to login:', { email, role });
    
    try {
      console.log('Calling authAPI.login...');
      // Call login API
      const response = await authAPI.login({ email, password, role });
      console.log('Login response:', response);
      
      if (response.data) {
        const tokenData = {
          access_token: response.data.access_token,
          refresh_token: response.data.refresh_token
        };
        
        // Get user profile
        try {
          const userResponse = await userAPI.getCurrentUserProfile();
          if (userResponse.data.success) {
            const userData = userResponse.data.data;
            onLoginSuccess(userData, tokenData);
          } else {
            onLoginSuccess({ email, role }, tokenData);
          }
        } catch (err) {
          // If getting profile fails, still proceed with login
          onLoginSuccess({ email, role }, tokenData);
        }
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'Login failed. Please check your credentials.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex">
      {/* Left Panel - Welcome Section */}
      <div className="w-1/2 bg-gradient-to-r from-[#2d1b4e] via-[#4a2c6a] to-[#5a3a7a] flex flex-col items-center justify-center p-12 relative overflow-hidden">
        {/* Decorative dots */}
        <div className="absolute inset-0 overflow-hidden">
          <div className="absolute top-20 left-20 w-2 h-2 bg-purple-300 rounded-full opacity-60"></div>
          <div className="absolute top-40 right-32 w-3 h-3 bg-pink-300 rounded-full opacity-50"></div>
          <div className="absolute bottom-32 left-40 w-2 h-2 bg-purple-200 rounded-full opacity-70"></div>
          <div className="absolute bottom-20 right-20 w-2.5 h-2.5 bg-pink-200 rounded-full opacity-60"></div>
          <div className="absolute top-60 left-60 w-2 h-2 bg-purple-300 rounded-full opacity-50"></div>
          <div className="absolute top-80 right-60 w-2 h-2 bg-pink-300 rounded-full opacity-40"></div>
          <div className="absolute bottom-60 right-40 w-2 h-2 bg-purple-200 rounded-full opacity-50"></div>
        </div>

        {/* Icon Graphic */}
        <div className="relative z-10 mb-10">
          <div className="relative flex items-center justify-center">
            {/* Dashed ring with glassmorphism */}
            <div className="absolute border-2 border-purple-400/40 border-dashed rounded-full w-56 h-56 animate-spin-slow backdrop-blur-sm"></div>
            
            {/* Main icon container with glassmorphism */}
            <div className="relative w-36 h-36 backdrop-blur-xl bg-white/10 border border-white/20 rounded-2xl flex flex-col items-center justify-center shadow-2xl">
              {/* Glass shine overlay */}
              <div className="absolute inset-0 bg-gradient-to-br from-white/20 via-transparent to-transparent rounded-2xl pointer-events-none"></div>
              
              {/* Top circle (camera/avatar) with vertical animation */}
              <div className="w-14 h-14 bg-white/90 backdrop-blur-sm rounded-full mb-3 flex items-center justify-center shadow-lg relative z-10 animate-float-vertical">
                <div className="w-10 h-10 bg-purple-400 rounded-full"></div>
              </div>
              {/* Bottom dot */}
              <div className="w-2.5 h-2.5 bg-white rounded-full relative z-10"></div>
            </div>
          </div>
        </div>

        {/* Welcome Text */}
        <div className="text-center z-10">
          <h1 className="text-5xl font-bold text-white mb-4">Welcome Back</h1>
          <p className="text-lg text-white/90 max-w-md">
            Access your HR dashboard and manage your team efficiently with our modern platform.
          </p>
        </div>
      </div>

      {/* Right Panel - Login Form */}
      <div className="w-1/2 bg-[#0f0c29] flex items-center justify-center p-12 relative overflow-hidden">
        {/* Background gradient overlay */}
        <div className="absolute inset-0 bg-gradient-to-br from-purple-900/20 via-transparent to-pink-900/20"></div>
        
        <div className="w-full max-w-md relative z-10">
          <GlassCard className="p-10">
            {/* Title */}
            <h2 className="text-4xl font-bold text-white mb-2">Login</h2>
            <p className="text-white/70 mb-8 text-sm">Enter your credentials to continue</p>

            {/* Login Form */}
            <form onSubmit={handleSubmit} className="space-y-6">
              {/* Email Field */}
              <Input
                type="email"
                id="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="@yudizsolutions.com"
                label="Email"
                icon={MdEmail}
                required
              />

              {/* Password Field */}
              <div>
                <Input
                  type={showPassword ? 'text' : 'password'}
                  id="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                  label="Password"
                  icon={MdLock}
                  required
                />
                <div className="flex justify-end mt-2">
                  <button
                    type="button"
                    onClick={() => onNavigate('forgot-password')}
                    className="text-sm text-purple-400 hover:text-purple-300 transition-colors"
                  >
                    Forgot password?
                  </button>
                </div>
              </div>

              {/* Role Dropdown */}
              <Select
                id="role"
                value={role}
                onChange={(e) => setRole(e.target.value)}
                label="Role"
                icon={MdPeople}
                options={[
                  { value: 'employee', label: 'Employee' },
                  { value: 'manager', label: 'Manager' },
                  { value: 'hr', label: 'HR' },
                  { value: 'department_head', label: 'Department Head' }
                ]}
                required
              />

              {/* Error Message */}
              {error && (
                <div className="backdrop-blur-md bg-red-500/20 border border-red-500/50 rounded-lg p-3 text-red-300 text-sm">
                  {error}
                </div>
              )}

              {/* Login Button */}
              <Button
                type="submit"
                variant="primary"
                loading={loading}
                className="w-full"
              >
                Login
              </Button>
            </form>

            {/* Sign Up Link */}
            <div className="mt-6 text-center">
              <p className="text-white/70">
                Don't have an account?{' '}
                <button
                  onClick={() => onNavigate('signup')}
                  className="text-purple-400 hover:text-purple-300 font-medium transition-colors"
                >
                  Sign Up
                </button>
              </p>
            </div>
          </GlassCard>
        </div>
      </div>
    </div>
  );
};

export default LoginPage;


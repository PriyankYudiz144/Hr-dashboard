import React, { useState } from 'react';
import { MdEmail, MdLock, MdPerson } from 'react-icons/md';
import { authAPI } from '../services/api';
import GlassCard from '../components/GlassCard';
import Input from '../components/Input';
import Button from '../components/Button';

const SignupPage = ({ onSignupSuccess, onNavigate }) => {
  const [formData, setFormData] = useState({
    email: '',
    password: '',
    confirmPassword: '',
    fullName: '',
    role: 'employee' // Default role, only HR can assign roles after registration
  });
  const [errors, setErrors] = useState({});
  const [loading, setLoading] = useState(false);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
    // Clear error when user starts typing
    if (errors[name]) {
      setErrors(prev => ({
        ...prev,
        [name]: ''
      }));
    }
  };

  const validateForm = () => {
    const newErrors = {};

    if (!formData.fullName.trim()) {
      newErrors.fullName = 'Full name is required';
    }

    if (!formData.email.trim()) {
      newErrors.email = 'Email is required';
    } else if (!/\S+@\S+\.\S+/.test(formData.email)) {
      newErrors.email = 'Email is invalid';
    }

    if (!formData.password) {
      newErrors.password = 'Password is required';
    } else if (formData.password.length < 6) {
      newErrors.password = 'Password must be at least 6 characters';
    }

    if (formData.password !== formData.confirmPassword) {
      newErrors.confirmPassword = 'Passwords do not match';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    if (!validateForm()) {
      return;
    }

    setLoading(true);
    setErrors({}); // Clear previous errors
    
    console.log('Attempting to register user:', { email: formData.email, fullName: formData.fullName });
    
    try {
      console.log('Calling authAPI.register...');
      const response = await authAPI.register({
        email: formData.email,
        password: formData.password,
        full_name: formData.fullName,
        role: 'employee' // Always set to employee during registration
      });

      console.log('Registration response:', response);

      // Check if response is successful (handle both response formats)
      const isSuccess = response?.data?.success === true || 
                       response?.status === 200 || 
                       response?.status === 201;
      
      if (isSuccess) {
        // Redirect to OTP verification
        console.log('Registration successful, redirecting to OTP page with email:', formData.email);
        onSignupSuccess(formData.email);
      } else {
        // Handle unexpected response format but still redirect
        console.warn('Unexpected response format:', response);
        setErrors({ submit: response?.data?.message || 'Registration completed. Redirecting to OTP verification...' });
        // Still redirect to OTP page after a short delay
        setTimeout(() => {
          onSignupSuccess(formData.email);
        }, 1500);
      }
    } catch (error) {
      console.error('Registration error:', error);
      const errorMessage = error.response?.data?.detail || 
                          error.response?.data?.message || 
                          error.message || 
                          'Registration failed. Please try again.';
      setErrors({ submit: errorMessage });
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
          <h1 className="text-5xl font-bold text-white mb-4">Join Us</h1>
          <p className="text-lg text-white/90 max-w-md">
            Create your account and start your journey with our HR dashboard platform. Your role will be assigned by HR after registration.
          </p>
        </div>
      </div>

      {/* Right Panel - Signup Form */}
      <div className="w-1/2 bg-[#0f0c29] flex items-center justify-center p-12 relative overflow-hidden">
        {/* Background gradient overlay */}
        <div className="absolute inset-0 bg-gradient-to-br from-purple-900/20 via-transparent to-pink-900/20"></div>
        
        <div className="w-full max-w-md relative z-10">
          <GlassCard className="p-10">
            {/* Title */}
            <h2 className="text-4xl font-bold text-white mb-2">Sign Up</h2>
            <p className="text-white/70 mb-8 text-sm">Create your account to get started</p>

            {/* Error Message */}
            {errors.submit && (
              <div className="backdrop-blur-md bg-red-500/20 border border-red-500/50 rounded-lg p-3 text-red-300 text-sm mb-6">
                {errors.submit}
              </div>
            )}

            {/* Signup Form */}
            <form onSubmit={handleSubmit} className="space-y-6">
              {/* Full Name Field */}
              <Input
                type="text"
                id="fullName"
                name="fullName"
                value={formData.fullName}
                onChange={handleChange}
                placeholder="Enter your full name"
                label="Full Name"
                icon={MdPerson}
                required
                error={errors.fullName}
              />

              {/* Email Field */}
              <Input
                type="email"
                id="email"
                name="email"
                value={formData.email}
                onChange={handleChange}
                placeholder="@yudizsolutions.com"
                label="Email"
                icon={MdEmail}
                required
                error={errors.email}
              />

              {/* Password Field */}
              <Input
                type="password"
                id="password"
                name="password"
                value={formData.password}
                onChange={handleChange}
                placeholder="••••••••"
                label="Password"
                icon={MdLock}
                required
                error={errors.password}
              />

              {/* Confirm Password Field */}
              <Input
                type="password"
                id="confirmPassword"
                name="confirmPassword"
                value={formData.confirmPassword}
                onChange={handleChange}
                placeholder="••••••••"
                label="Confirm Password"
                icon={MdLock}
                required
                error={errors.confirmPassword}
              />

              {/* Info Message about Role */}
              <div className="backdrop-blur-md bg-blue-500/20 border border-blue-500/50 rounded-lg p-3 text-blue-300 text-sm">
                <p className="text-xs">
                  <strong>Note:</strong> Your account will be created as an Employee. Role assignment will be handled by HR after registration.
                </p>
              </div>

              {/* Sign Up Button */}
              <Button
                type="submit"
                variant="primary"
                loading={loading}
                className="w-full"
              >
                Sign Up
              </Button>
            </form>

            {/* Login Link */}
            <div className="mt-6 text-center">
              <p className="text-white/70">
                Already have an account?{' '}
                <button
                  onClick={() => onNavigate('login')}
                  className="text-purple-400 hover:text-purple-300 font-medium transition-colors"
                >
                  Login
                </button>
              </p>
            </div>
          </GlassCard>
        </div>
      </div>
    </div>
  );
};

export default SignupPage;

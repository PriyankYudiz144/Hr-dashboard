import React, { useState } from 'react';
import { MdEmail } from 'react-icons/md';
import { authAPI } from '../services/api';
import GlassCard from '../components/GlassCard';
import Input from '../components/Input';
import Button from '../components/Button';

const ForgotPasswordPage = ({ onOtpSent, onNavigate }) => {
  const [email, setEmail] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [success, setSuccess] = useState(false);

  const handleChange = (e) => {
    setEmail(e.target.value);
    setError('');
  };

  const validateEmail = (email) => {
    return /\S+@\S+\.\S+/.test(email);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSuccess(false);

    if (!email.trim()) {
      setError('Email is required');
      return;
    }

    if (!validateEmail(email)) {
      setError('Please enter a valid email address');
      return;
    }

    setLoading(true);
    
    console.log('Requesting password reset for:', email);
    
    try {
      console.log('Calling authAPI.requestForgotPassword...');
      const response = await authAPI.requestForgotPassword({ email });
      console.log('Forgot password response:', response);

      if (response.data.success) {
        setSuccess(true);
        // Redirect to OTP verification after a short delay
        setTimeout(() => {
          onOtpSent(email);
        }, 2000);
      }
    } catch (error) {
      // Don't reveal if email exists for security
      setSuccess(true);
      setTimeout(() => {
        onOtpSent(email);
      }, 2000);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center p-8 bg-gradient-to-br from-[#0f0c29] via-[#302b63] to-[#24243e]">
      <div className="w-full max-w-md">
        <GlassCard className="p-10">
          {/* Title */}
          <h2 className="text-4xl font-bold text-white mb-2">Forgot Password</h2>
          <p className="text-white/70 mb-8 text-sm">
            Enter your email address and we'll send you an OTP to reset your password
          </p>

          {/* Success Message */}
          {success && (
            <div className="backdrop-blur-md bg-green-500/20 border border-green-500/50 rounded-lg p-3 text-green-300 text-sm mb-6">
              If the email exists, an OTP has been sent. Redirecting to verification...
            </div>
          )}

          {/* Error Message */}
          {error && (
            <div className="backdrop-blur-md bg-red-500/20 border border-red-500/50 rounded-lg p-3 text-red-300 text-sm mb-6">
              {error}
            </div>
          )}

          {/* Forgot Password Form */}
          <form onSubmit={handleSubmit} className="space-y-6">
            {/* Email Field */}
            <Input
              type="email"
              id="email"
              name="email"
              value={email}
              onChange={handleChange}
              placeholder="@yudizsolutions.com"
              label="Email"
              icon={MdEmail}
              required
              error={error}
              disabled={success}
            />

            {/* Submit Button */}
            <Button
              type="submit"
              variant="primary"
              loading={loading}
              className="w-full"
              disabled={success}
            >
              Send OTP
            </Button>
          </form>

          {/* Back to Login Link */}
          <div className="mt-6 text-center">
            <button
              onClick={() => onNavigate('login')}
              className="text-purple-400 hover:text-purple-300 font-medium transition-colors"
            >
              ← Back to Login
            </button>
          </div>
        </GlassCard>
      </div>
    </div>
  );
};

export default ForgotPasswordPage;

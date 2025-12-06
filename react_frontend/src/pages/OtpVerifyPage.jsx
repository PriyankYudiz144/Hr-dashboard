import React, { useState, useEffect, useRef } from 'react';
import { MdEmail, MdLock } from 'react-icons/md';
import { authAPI } from '../services/api';
import GlassCard from '../components/GlassCard';
import Input from '../components/Input';
import Button from '../components/Button';

const OtpVerifyPage = ({ email, type = 'email_verification', onOtpSuccess, onNavigate }) => {
  const [otp, setOtp] = useState(['', '', '', '', '', '']);
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const [showPasswordReset, setShowPasswordReset] = useState(false);
  const [hashId, setHashId] = useState('');
  const inputRefs = useRef([]);

  const isPasswordReset = type === 'forgot_password' || type === 'password_reset';

  // Get email from localStorage if not provided
  const userEmail = email || localStorage.getItem('signupEmail') || localStorage.getItem('forgotEmail') || '';

  // If no email, show error or redirect
  if (!userEmail) {
    return (
      <div className="min-h-screen flex items-center justify-center p-8 bg-gradient-to-br from-[#0f0c29] via-[#302b63] to-[#24243e]">
        <div className="w-full max-w-md">
          <GlassCard className="p-10">
            <h2 className="text-4xl font-bold text-white mb-2">Error</h2>
            <p className="text-white/70 mb-8 text-sm">Email not found. Please try signing up again.</p>
            <Button
              onClick={() => onNavigate('signup')}
              variant="primary"
              className="w-full"
            >
              Go to Sign Up
            </Button>
          </GlassCard>
        </div>
      </div>
    );
  }

  useEffect(() => {
    // Focus first input on mount
    if (inputRefs.current[0]) {
      inputRefs.current[0].focus();
    }
  }, []);

  const handleOtpChange = (index, value) => {
    // Only allow numbers
    if (value && !/^\d$/.test(value)) {
      return;
    }

    const newOtp = [...otp];
    newOtp[index] = value;
    setOtp(newOtp);
    setError('');

    // Auto-focus next input
    if (value && index < 5) {
      inputRefs.current[index + 1]?.focus();
    }
  };

  const handleKeyDown = (index, e) => {
    // Handle backspace
    if (e.key === 'Backspace' && !otp[index] && index > 0) {
      inputRefs.current[index - 1]?.focus();
    }
  };

  const handlePaste = (e) => {
    e.preventDefault();
    const pastedData = e.clipboardData.getData('text').trim();
    
    if (/^\d{6}$/.test(pastedData)) {
      const newOtp = pastedData.split('');
      setOtp(newOtp);
      // Focus last input
      inputRefs.current[5]?.focus();
    }
  };

  const handleVerifyOtp = async () => {
    const otpString = otp.join('');
    
    if (otpString.length !== 6) {
      setError('Please enter the complete 6-digit OTP');
      return;
    }

    setLoading(true);
    setError('');

    console.log('Verifying OTP:', { email: userEmail, type: isPasswordReset ? 'password_reset' : 'email_verification' });

    try {
      console.log('Calling authAPI.verifyEmail...');
      const response = await authAPI.verifyEmail({
        email: userEmail,
        otp: otpString,
        type: isPasswordReset ? 'password_reset' : 'email_verification'
      });
      console.log('Verify email response:', response);

      if (response.data.success) {
        if (isPasswordReset) {
          // Store hash_id for password reset
          setHashId(response.data.data?.hash_id || '');
          setShowPasswordReset(true);
        } else {
          // Email verification successful, get tokens
          try {
            // After email verification, user needs to login
            // For now, redirect to login
            onNavigate('login');
          } catch (err) {
            console.error('Error after verification:', err);
            onNavigate('login');
          }
        }
      }
    } catch (error) {
      const errorMessage = error.response?.data?.detail || 'Invalid or expired OTP. Please try again.';
      setError(errorMessage);
      // Clear OTP on error
      setOtp(['', '', '', '', '', '']);
      inputRefs.current[0]?.focus();
    } finally {
      setLoading(false);
    }
  };

  const handleResendOtp = async () => {
    setLoading(true);
    setError('');
    setOtp(['', '', '', '', '', '']);

    try {
      await authAPI.resendOtp({ email: userEmail });
      // Focus first input
      inputRefs.current[0]?.focus();
    } catch (error) {
      setError('Failed to resend OTP. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleResetPassword = async () => {
    if (!newPassword || newPassword.length < 6) {
      setError('Password must be at least 6 characters');
      return;
    }

    if (newPassword !== confirmPassword) {
      setError('Passwords do not match');
      return;
    }

    if (!hashId) {
      setError('Invalid reset token. Please request a new password reset.');
      return;
    }

    setLoading(true);
    setError('');

    try {
      const response = await authAPI.resetPassword({
        hash_id: hashId,
        new_password: newPassword
      });

      if (response.data.success) {
        // Password reset successful, redirect to login
        onNavigate('login');
      }
    } catch (error) {
      const errorMessage = error.response?.data?.detail || 'Failed to reset password. Please try again.';
      setError(errorMessage);
    } finally {
      setLoading(false);
    }
  };

  if (showPasswordReset) {
    return (
      <div className="min-h-screen flex items-center justify-center p-8 bg-gradient-to-br from-[#0f0c29] via-[#302b63] to-[#24243e]">
        <div className="w-full max-w-md">
          <GlassCard className="p-10">
            <h2 className="text-4xl font-bold text-white mb-2">Reset Password</h2>
            <p className="text-white/70 mb-8 text-sm">Enter your new password</p>

            {error && (
              <div className="backdrop-blur-md bg-red-500/20 border border-red-500/50 rounded-lg p-3 text-red-300 text-sm mb-6">
                {error}
              </div>
            )}

            <div className="space-y-6">
              <Input
                type="password"
                id="newPassword"
                name="newPassword"
                value={newPassword}
                onChange={(e) => {
                  setNewPassword(e.target.value);
                  setError('');
                }}
                placeholder="Enter new password"
                label="New Password"
                icon={MdLock}
                required
                error={error && !confirmPassword ? error : ''}
              />

              <Input
                type="password"
                id="confirmPassword"
                name="confirmPassword"
                value={confirmPassword}
                onChange={(e) => {
                  setConfirmPassword(e.target.value);
                  setError('');
                }}
                placeholder="Confirm new password"
                label="Confirm Password"
                icon={MdLock}
                required
                error={error && confirmPassword ? error : ''}
              />

              <Button
                onClick={handleResetPassword}
                variant="primary"
                loading={loading}
                className="w-full"
              >
                Reset Password
              </Button>

              <div className="text-center">
                <button
                  onClick={() => onNavigate('login')}
                  className="text-purple-400 hover:text-purple-300 font-medium transition-colors text-sm"
                >
                  ← Back to Login
                </button>
              </div>
            </div>
          </GlassCard>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen flex items-center justify-center p-8 bg-gradient-to-br from-[#0f0c29] via-[#302b63] to-[#24243e]">
      <div className="w-full max-w-md">
        <GlassCard className="p-10">
          {/* Title */}
          <h2 className="text-4xl font-bold text-white mb-2">
            {isPasswordReset ? 'Verify OTP' : 'Verify Email'}
          </h2>
          <p className="text-white/70 mb-2 text-sm">
            {isPasswordReset 
              ? 'Enter the OTP sent to your email to reset your password'
              : 'Enter the OTP sent to your email to verify your account'
            }
          </p>
          <p className="text-purple-400 mb-8 text-sm font-medium">{userEmail}</p>

          {/* Error Message */}
          {error && (
            <div className="backdrop-blur-md bg-red-500/20 border border-red-500/50 rounded-lg p-3 text-red-300 text-sm mb-6">
              {error}
            </div>
          )}

          {/* OTP Input Fields */}
          <div className="mb-6">
            <label className="block text-white/90 text-sm font-medium mb-4">
              Enter 6-digit OTP
            </label>
            <div className="flex gap-3 justify-center">
              {otp.map((digit, index) => (
                <input
                  key={index}
                  ref={(el) => (inputRefs.current[index] = el)}
                  type="text"
                  inputMode="numeric"
                  maxLength={1}
                  value={digit}
                  onChange={(e) => handleOtpChange(index, e.target.value)}
                  onKeyDown={(e) => handleKeyDown(index, e)}
                  onPaste={index === 0 ? handlePaste : undefined}
                  className="w-14 h-14 text-center text-2xl font-bold backdrop-blur-md bg-white/10 border border-white/20 rounded-lg text-white focus:outline-none focus:ring-2 focus:ring-purple-400/50 focus:border-purple-400/50 transition-all"
                />
              ))}
            </div>
          </div>

          {/* Verify Button */}
          <Button
            onClick={handleVerifyOtp}
            variant="primary"
            loading={loading}
            className="w-full mb-4"
          >
            Verify OTP
          </Button>

          {/* Resend OTP */}
          <div className="text-center mb-6">
            <button
              onClick={handleResendOtp}
              disabled={loading}
              className="text-purple-400 hover:text-purple-300 font-medium transition-colors text-sm disabled:opacity-50"
            >
              Resend OTP
            </button>
          </div>

          {/* Back Link */}
          <div className="text-center">
            <button
              onClick={() => onNavigate(isPasswordReset ? 'forgot-password' : 'signup')}
              className="text-white/70 hover:text-white font-medium transition-colors text-sm"
            >
              ← Back
            </button>
          </div>
        </GlassCard>
      </div>
    </div>
  );
};

export default OtpVerifyPage;

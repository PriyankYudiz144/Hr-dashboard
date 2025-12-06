import React from 'react';

const DepartmentHeadDashboard = ({ user, token, onLogout, onViewProfile }) => {
  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-[#0f0c29] via-[#302b63] to-[#24243e]">
      <div className="text-white text-center">
        <h1 className="text-4xl font-bold mb-4">Department Head Dashboard</h1>
        <p className="mb-4">This page is under construction</p>
        <button
          onClick={onLogout}
          className="px-6 py-2 bg-purple-600 rounded-lg hover:bg-purple-700 transition-colors"
        >
          Logout
        </button>
      </div>
    </div>
  );
};

export default DepartmentHeadDashboard;


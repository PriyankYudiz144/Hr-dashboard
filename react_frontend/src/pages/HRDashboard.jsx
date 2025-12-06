import React, { useState, useEffect } from 'react';
import { 
  MdPeople, 
  MdEvent, 
  MdWarning, 
  MdSearch, 
  MdEmail, 
  MdBusiness, 
  MdCalendarToday,
  MdVisibility,
  MdAdd,
  MdArrowForward,
  MdSchedule,
  MdEdit,
  MdDelete,
  MdClose,
  MdSave
} from 'react-icons/md';
import { userAPI, meetingAPI, adminAPI, feedbackAPI } from '../services/api';
import GlassCard from '../components/GlassCard';
import Input from '../components/Input';
import Button from '../components/Button';
import Select from '../components/Select';

const HRDashboard = ({ user, token, onLogout, onViewProfile }) => {
  const [activeTab, setActiveTab] = useState('employees');
  const [employees, setEmployees] = useState([]);
  const [meetings, setMeetings] = useState([]);
  const [stats, setStats] = useState({
    totalEmployees: 0,
    meetings30Days: 0,
    pendingFollowUps: 0,
    criticalIssues: 0
  });
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedMeeting, setSelectedMeeting] = useState(null);
  const [showMeetingModal, setShowMeetingModal] = useState(false);
  const [showCreateMeetingModal, setShowCreateMeetingModal] = useState(false);
  const [meetingCategories, setMeetingCategories] = useState([]);
  const [refreshTrigger, setRefreshTrigger] = useState(0);

  // Meeting form state
  const [meetingForm, setMeetingForm] = useState({
    employee_id: '',
    category: '',
    summary: '',
    talking_points: '',
    decisions: '',
    follow_up_date: '',
    status: 'scheduled',
    severity: 'medium',
    tags: ''
  });

  useEffect(() => {
    fetchDashboardData();
    fetchMeetingCategories();
  }, [refreshTrigger]);

  const fetchDashboardData = async () => {
    try {
      setLoading(true);
      
      // Use dashboard-stats API for better statistics
      try {
        const statsResponse = await adminAPI.getDashboardStats();
        if (statsResponse.data.success) {
          const statsData = statsResponse.data.data;
          setStats({
            totalEmployees: statsData.employees?.total || 0,
            meetings30Days: statsData.meetings?.recent || 0,
            pendingFollowUps: statsData.meetings?.scheduled || 0,
            criticalIssues: 0 // Calculate from meetings
          });
        }
      } catch (error) {
        console.error('Error fetching dashboard stats:', error);
      }
      
      // Fetch users/employees
      try {
        const usersResponse = await userAPI.getUsers({ limit: 1000 });
        if (usersResponse.data.success) {
          const allUsers = usersResponse.data.data.users || [];
          // Get all users with employee data
          const employeeUsers = allUsers.filter(u => u.employee);
          setEmployees(employeeUsers);
        }
      } catch (error) {
        console.error('Error fetching users:', error);
      }

      // Fetch meetings
      try {
        const meetingsResponse = await meetingAPI.getMeetings({ limit: 100 });
        if (meetingsResponse.data.success) {
          const allMeetings = meetingsResponse.data.data.meetings || [];
          setMeetings(allMeetings);
          
          // Calculate additional stats from meetings
          const now = new Date();
          const thirtyDaysAgo = new Date(now.getTime() - 30 * 24 * 60 * 60 * 1000);
          const recentMeetings = allMeetings.filter(m => {
            if (!m.meeting_date) return false;
            const meetingDate = new Date(m.meeting_date);
            return meetingDate >= thirtyDaysAgo;
          });
          
          const pendingFollowUps = allMeetings.filter(m => 
            m.status === 'scheduled' || (m.follow_up_date && new Date(m.follow_up_date) > now)
          );
          
          const criticalIssues = allMeetings.filter(m => 
            m.severity === 'high' || m.severity === 'critical'
          );

          setStats(prev => ({
            ...prev,
            meetings30Days: recentMeetings.length,
            pendingFollowUps: pendingFollowUps.length,
            criticalIssues: criticalIssues.length
          }));
        }
      } catch (error) {
        console.error('Error fetching meetings:', error);
      }

    } catch (error) {
      console.error('Error fetching dashboard data:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchMeetingCategories = async () => {
    try {
      const response = await meetingAPI.getMeetingCategories();
      if (response.data.success) {
        setMeetingCategories(response.data.data || []);
      }
    } catch (error) {
      console.error('Error fetching meeting categories:', error);
    }
  };

  const handleViewMeeting = async (meetingId) => {
    try {
      const response = await meetingAPI.getMeetingById(meetingId);
      if (response.data.success) {
        setSelectedMeeting(response.data.data);
        setShowMeetingModal(true);
      }
    } catch (error) {
      console.error('Error fetching meeting details:', error);
      alert('Failed to load meeting details');
    }
  };

  const handleCreateMeeting = async (e) => {
    e.preventDefault();
    try {
      const response = await meetingAPI.createMeeting(meetingForm);
      if (response.data.success) {
        alert('Meeting created successfully!');
        setShowCreateMeetingModal(false);
        setMeetingForm({
          employee_id: '',
          category: '',
          summary: '',
          talking_points: '',
          decisions: '',
          follow_up_date: '',
          status: 'scheduled',
          severity: 'medium',
          tags: ''
        });
        setRefreshTrigger(prev => prev + 1);
      }
    } catch (error) {
      console.error('Error creating meeting:', error);
      alert(error.response?.data?.detail || 'Failed to create meeting');
    }
  };

  const handleUpdateMeeting = async () => {
    if (!selectedMeeting) return;
    
    try {
      const updateData = {
        category: selectedMeeting.category?.name || selectedMeeting.category,
        summary: selectedMeeting.summary,
        talking_points: selectedMeeting.talking_points,
        decisions: selectedMeeting.decisions,
        status: selectedMeeting.status,
        severity: selectedMeeting.severity,
        tags: selectedMeeting.tags,
        follow_up_date: selectedMeeting.follow_up_date
      };

      const response = await meetingAPI.updateMeeting(selectedMeeting.id, updateData);
      if (response.data.success) {
        alert('Meeting updated successfully!');
        setRefreshTrigger(prev => prev + 1);
        setShowMeetingModal(false);
        setSelectedMeeting(null);
      }
    } catch (error) {
      console.error('Error updating meeting:', error);
      alert(error.response?.data?.detail || 'Failed to update meeting');
    }
  };

  const handleDeleteMeeting = async (meetingId) => {
    if (!window.confirm('Are you sure you want to delete this meeting?')) {
      return;
    }

    try {
      const response = await meetingAPI.deleteMeeting(meetingId);
      if (response.data.success) {
        alert('Meeting deleted successfully!');
        setRefreshTrigger(prev => prev + 1);
        setShowMeetingModal(false);
        setSelectedMeeting(null);
      }
    } catch (error) {
      console.error('Error deleting meeting:', error);
      alert(error.response?.data?.detail || 'Failed to delete meeting');
    }
  };

  const filteredEmployees = employees.filter(emp => {
    if (!searchQuery) return true;
    const query = searchQuery.toLowerCase();
    const name = emp.full_name?.toLowerCase() || '';
    const email = emp.email?.toLowerCase() || '';
    const department = emp.employee?.department?.toLowerCase() || '';
    const position = emp.employee?.position?.toLowerCase() || '';
    return name.includes(query) || email.includes(query) || 
           department.includes(query) || position.includes(query);
  });

  const filteredMeetings = meetings.filter(m => {
    if (!searchQuery) return true;
    const query = searchQuery.toLowerCase();
    const title = m.title?.toLowerCase() || '';
    const summary = m.summary?.toLowerCase() || '';
    const employeeName = m.employee?.name?.toLowerCase() || '';
    return title.includes(query) || summary.includes(query) || employeeName.includes(query);
  });

  const pendingMeetings = meetings.filter(m => 
    m.status === 'scheduled' || (m.follow_up_date && new Date(m.follow_up_date) > new Date())
  );

  const formatDate = (dateString) => {
    if (!dateString) return '';
    const date = new Date(dateString);
    return date.toLocaleDateString('en-GB', { day: '2-digit', month: '2-digit', year: 'numeric' });
  };

  const formatTime = (timeString) => {
    if (!timeString) return '';
    const time = new Date(`2000-01-01T${timeString}`);
    return time.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit', hour12: false });
  };

  const getStatusColor = (status) => {
    switch (status?.toLowerCase()) {
      case 'completed': return 'bg-green-500/20 text-green-400';
      case 'scheduled': return 'bg-blue-500/20 text-blue-400';
      case 'cancelled': return 'bg-red-500/20 text-red-400';
      default: return 'bg-gray-500/20 text-gray-400';
    }
  };

  const getSeverityColor = (severity) => {
    switch (severity?.toLowerCase()) {
      case 'critical':
      case 'high': return 'bg-red-500/20 text-red-400';
      case 'medium': return 'bg-yellow-500/20 text-yellow-400';
      case 'low': return 'bg-green-500/20 text-green-400';
      default: return 'bg-gray-500/20 text-gray-400';
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-[#0f0c29] via-[#302b63] to-[#24243e] flex items-center justify-center">
        <div className="text-white text-xl">Loading...</div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-[#0f0c29] via-[#302b63] to-[#24243e] p-8">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-8 flex justify-between items-start">
          <div>
            <h1 className="text-4xl font-bold text-white mb-2">HR Dashboard</h1>
            <p className="text-white/70">Welcome, {user?.full_name || 'HR Admin'}</p>
          </div>
          <div className="flex gap-4">
            <button
              onClick={() => setShowCreateMeetingModal(true)}
              className="backdrop-blur-md bg-white/10 border border-white/20 px-6 py-3 rounded-lg text-white hover:bg-white/20 transition-all flex items-center gap-2 shadow-lg"
            >
              <MdAdd size={20} />
              Log New Meeting
            </button>
            <button
              onClick={onLogout}
              className="backdrop-blur-md bg-white/10 border border-white/20 px-6 py-3 rounded-lg text-white hover:bg-white/20 transition-all flex items-center gap-2 shadow-lg"
            >
              Logout
              <MdArrowForward size={20} />
            </button>
          </div>
        </div>

        {/* Summary Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <GlassCard className="p-6">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-white/70 text-sm font-medium">Total Employees</h3>
              <MdPeople className="text-white/40" size={24} />
            </div>
            <p className="text-3xl font-bold text-white mb-1">{stats.totalEmployees}</p>
            <p className="text-white/50 text-sm">Active employees</p>
          </GlassCard>

          <GlassCard className="p-6">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-white/70 text-sm font-medium">Meetings (30 days)</h3>
              <MdEvent className="text-white/40" size={24} />
            </div>
            <p className="text-3xl font-bold text-white mb-1">{stats.meetings30Days}</p>
            <p className="text-white/50 text-sm">Last month</p>
          </GlassCard>

          <GlassCard className="p-6">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-white/70 text-sm font-medium">Pending Follow-ups</h3>
              <MdWarning className="text-orange-400" size={24} />
            </div>
            <p className="text-3xl font-bold text-white mb-1">{stats.pendingFollowUps}</p>
            <p className="text-white/50 text-sm">Require action</p>
          </GlassCard>

          <GlassCard className="p-6">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-white/70 text-sm font-medium">Critical Issues</h3>
              <MdWarning className="text-red-400" size={24} />
            </div>
            <p className="text-3xl font-bold text-white mb-1">{stats.criticalIssues}</p>
            <p className="text-white/50 text-sm">High priority</p>
          </GlassCard>
        </div>

        {/* Navigation Tabs */}
        <div className="flex gap-2 mb-6">
          <button
            onClick={() => setActiveTab('employees')}
            className={`px-6 py-3 rounded-lg font-medium transition-all ${
              activeTab === 'employees'
                ? 'backdrop-blur-md bg-white/20 text-white border border-white/30'
                : 'backdrop-blur-md bg-white/5 text-white/70 border border-white/10 hover:bg-white/10'
            }`}
          >
            All Employees
          </button>
          <button
            onClick={() => setActiveTab('meetings')}
            className={`px-6 py-3 rounded-lg font-medium transition-all ${
              activeTab === 'meetings'
                ? 'backdrop-blur-md bg-white/20 text-white border border-white/30'
                : 'backdrop-blur-md bg-white/5 text-white/70 border border-white/10 hover:bg-white/10'
            }`}
          >
            Recent Meetings
          </button>
          <button
            onClick={() => setActiveTab('pending')}
            className={`px-6 py-3 rounded-lg font-medium transition-all ${
              activeTab === 'pending'
                ? 'backdrop-blur-md bg-white/20 text-white border border-white/30'
                : 'backdrop-blur-md bg-white/5 text-white/70 border border-white/10 hover:bg-white/10'
            }`}
          >
            Pending Actions
          </button>
        </div>

        {/* Main Content Area */}
        <GlassCard className="p-8">
          {/* Search Bar */}
          <div className="mb-6">
            <div className="relative">
              <MdSearch className="absolute left-4 top-1/2 transform -translate-y-1/2 text-white/60" size={20} />
              <input
                type="text"
                placeholder="Search by name, email, department, or position..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="w-full pl-12 pr-4 py-3 backdrop-blur-md bg-white/10 border border-white/20 rounded-lg text-white placeholder-white/50 focus:outline-none focus:ring-2 focus:ring-purple-400/50 focus:border-purple-400/50 transition-all"
              />
            </div>
          </div>

          {/* Employees Tab */}
          {activeTab === 'employees' && (
            <div>
              <h2 className="text-2xl font-bold text-white mb-6">Employees</h2>
              <div className="space-y-4">
                {filteredEmployees.length === 0 ? (
                  <p className="text-white/70 text-center py-8">No employees found</p>
                ) : (
                  filteredEmployees.map((emp) => (
                    <div
                      key={emp.id}
                      className="backdrop-blur-md bg-white/5 rounded-lg p-6 border border-white/10 hover:bg-white/10 transition-all"
                    >
                      <div className="flex justify-between items-start">
                        <div className="flex-1">
                          <h3 className="text-xl font-bold text-white mb-3">{emp.full_name}</h3>
                          <div className="flex flex-wrap gap-4 text-white/70 text-sm">
                            <span className="backdrop-blur-sm bg-white/5 px-3 py-1 rounded-full border border-white/10">
                              {emp.employee?.department || 'N/A'}
                            </span>
                            <div className="flex items-center gap-2">
                              <MdEmail size={16} />
                              {emp.email}
                            </div>
                            <div className="flex items-center gap-2">
                              <MdBusiness size={16} />
                              {emp.employee?.position || 'N/A'}
                            </div>
                            {emp.employee?.hire_date && (
                              <div className="flex items-center gap-2">
                                <MdCalendarToday size={16} />
                                Joined {formatDate(emp.employee.hire_date)}
                              </div>
                            )}
                          </div>
                        </div>
                        <button
                          onClick={() => onViewProfile(emp)}
                          className="backdrop-blur-sm bg-white/10 border border-white/20 px-4 py-2 rounded-lg text-white hover:bg-white/20 transition-all flex items-center gap-2"
                        >
                          <MdVisibility size={18} />
                          View Profile
                        </button>
                      </div>
                    </div>
                  ))
                )}
              </div>
            </div>
          )}

          {/* Meetings Tab */}
          {activeTab === 'meetings' && (
            <div>
              <h2 className="text-2xl font-bold text-white mb-6">Recent Meetings</h2>
              <div className="space-y-4">
                {filteredMeetings.length === 0 ? (
                  <p className="text-white/70 text-center py-8">No meetings found</p>
                ) : (
                  filteredMeetings.slice(0, 10).map((meeting) => (
                    <div
                      key={meeting.id}
                      className="backdrop-blur-md bg-white/5 rounded-lg p-6 border border-white/10 hover:bg-white/10 transition-all cursor-pointer"
                      onClick={() => handleViewMeeting(meeting.id)}
                    >
                      <div className="flex justify-between items-start mb-4">
                        <div>
                          <h3 className="text-xl font-bold text-white mb-2">{meeting.title || 'Meeting'}</h3>
                          <p className="text-purple-400 hover:text-purple-300 cursor-pointer">
                            {meeting.employee?.name || 'Unknown Employee'}
                          </p>
                        </div>
                        <div className="flex gap-2">
                          {meeting.category && (
                            <span className={`px-3 py-1 rounded-full text-xs font-medium ${getSeverityColor(meeting.severity)}`}>
                              {meeting.category.name || meeting.category}
                            </span>
                          )}
                          <span className={`px-3 py-1 rounded-full text-xs font-medium ${getStatusColor(meeting.status)}`}>
                            {meeting.status || 'scheduled'}
                          </span>
                        </div>
                      </div>
                      <div className="flex gap-6 text-white/70 text-sm mb-3">
                        {meeting.meeting_date && (
                          <div className="flex items-center gap-2">
                            <MdCalendarToday size={16} />
                            {formatDate(meeting.meeting_date)}
                          </div>
                        )}
                        {meeting.meeting_time && (
                          <div className="flex items-center gap-2">
                            <MdSchedule size={16} />
                            {formatTime(meeting.meeting_time)}
                          </div>
                        )}
                      </div>
                      {meeting.summary && (
                        <p className="text-white/80 text-sm line-clamp-2">{meeting.summary}</p>
                      )}
                    </div>
                  ))
                )}
              </div>
            </div>
          )}

          {/* Pending Actions Tab */}
          {activeTab === 'pending' && (
            <div>
              <h2 className="text-2xl font-bold text-white mb-6">Pending Actions</h2>
              <div className="space-y-4">
                {pendingMeetings.length === 0 ? (
                  <p className="text-white/70 text-center py-8">No pending actions</p>
                ) : (
                  pendingMeetings.map((meeting) => (
                    <div
                      key={meeting.id}
                      className="backdrop-blur-md bg-white/5 rounded-lg p-6 border border-white/10 hover:bg-white/10 transition-all cursor-pointer"
                      onClick={() => handleViewMeeting(meeting.id)}
                    >
                      <div className="flex justify-between items-start">
                        <div className="flex-1">
                          <h3 className="text-xl font-bold text-white mb-2">{meeting.title || 'Meeting'}</h3>
                          <p className="text-purple-400 hover:text-purple-300">
                            {meeting.employee?.name || 'Unknown Employee'}
                          </p>
                          {meeting.follow_up_date && (
                            <div className="flex items-center gap-2 mt-2 text-orange-400">
                              <MdSchedule size={16} />
                              Follow-up scheduled: {formatDate(meeting.follow_up_date)}
                            </div>
                          )}
                        </div>
                        <div className="flex gap-2">
                          {meeting.category && (
                            <span className={`px-3 py-1 rounded-full text-xs font-medium ${getSeverityColor(meeting.severity)}`}>
                              {meeting.category.name || meeting.category}
                            </span>
                          )}
                        </div>
                      </div>
                      {meeting.summary && (
                        <p className="text-white/80 text-sm mt-3 line-clamp-2">{meeting.summary}</p>
                      )}
                    </div>
                  ))
                )}
              </div>
            </div>
          )}
        </GlassCard>
      </div>

      {/* Create Meeting Modal */}
      {showCreateMeetingModal && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center p-4 z-50">
          <GlassCard className="p-8 max-w-2xl w-full max-h-[90vh] overflow-y-auto">
            <div className="flex justify-between items-start mb-6">
              <h2 className="text-3xl font-bold text-white">Create New Meeting</h2>
              <button
                onClick={() => setShowCreateMeetingModal(false)}
                className="text-white/70 hover:text-white"
              >
                <MdClose size={24} />
              </button>
            </div>
            
            <form onSubmit={handleCreateMeeting} className="space-y-6">
              <Select
                id="employee_id"
                name="employee_id"
                value={meetingForm.employee_id}
                onChange={(e) => setMeetingForm({...meetingForm, employee_id: e.target.value})}
                label="Employee"
                options={employees.map(emp => ({
                  value: emp.employee?.employee_id || emp.id.toString(),
                  label: `${emp.full_name} (${emp.employee?.employee_id || 'N/A'})`
                }))}
                required
              />

              <Select
                id="category"
                name="category"
                value={meetingForm.category}
                onChange={(e) => setMeetingForm({...meetingForm, category: e.target.value})}
                label="Category"
                options={meetingCategories.map(cat => ({
                  value: cat.name,
                  label: cat.name
                }))}
              />

              <Input
                type="text"
                id="summary"
                name="summary"
                value={meetingForm.summary}
                onChange={(e) => setMeetingForm({...meetingForm, summary: e.target.value})}
                placeholder="Meeting summary"
                label="Summary"
                required
              />

              <div>
                <label className="block text-white/90 text-sm font-medium mb-2">Talking Points</label>
                <textarea
                  id="talking_points"
                  name="talking_points"
                  value={meetingForm.talking_points}
                  onChange={(e) => setMeetingForm({...meetingForm, talking_points: e.target.value})}
                  className="w-full px-4 py-3 backdrop-blur-md bg-white/10 border border-white/20 rounded-lg text-white placeholder-white/50 focus:outline-none focus:ring-2 focus:ring-purple-400/50 focus:border-purple-400/50 transition-all"
                  rows="3"
                  placeholder="Key talking points..."
                />
              </div>

              <div>
                <label className="block text-white/90 text-sm font-medium mb-2">Decisions</label>
                <textarea
                  id="decisions"
                  name="decisions"
                  value={meetingForm.decisions}
                  onChange={(e) => setMeetingForm({...meetingForm, decisions: e.target.value})}
                  className="w-full px-4 py-3 backdrop-blur-md bg-white/10 border border-white/20 rounded-lg text-white placeholder-white/50 focus:outline-none focus:ring-2 focus:ring-purple-400/50 focus:border-purple-400/50 transition-all"
                  rows="3"
                  placeholder="Decisions made..."
                />
              </div>

              <Input
                type="date"
                id="follow_up_date"
                name="follow_up_date"
                value={meetingForm.follow_up_date}
                onChange={(e) => setMeetingForm({...meetingForm, follow_up_date: e.target.value})}
                label="Follow-up Date"
              />

              <div className="flex gap-4">
                <Button type="submit" variant="primary" className="flex-1">
                  <MdSave size={20} />
                  Create Meeting
                </Button>
                <Button type="button" variant="secondary" onClick={() => setShowCreateMeetingModal(false)}>
                  Cancel
                </Button>
              </div>
            </form>
          </GlassCard>
        </div>
      )}

      {/* Meeting Detail Modal */}
      {showMeetingModal && selectedMeeting && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center p-4 z-50">
          <GlassCard className="p-8 max-w-3xl w-full max-h-[90vh] overflow-y-auto">
            <div className="flex justify-between items-start mb-6">
              <h2 className="text-3xl font-bold text-white">{selectedMeeting.title || 'Meeting Details'}</h2>
              <div className="flex gap-2">
                <button
                  onClick={handleUpdateMeeting}
                  className="backdrop-blur-sm bg-blue-500/20 border border-blue-500/50 px-4 py-2 rounded-lg text-blue-300 hover:bg-blue-500/30 transition-all flex items-center gap-2"
                >
                  <MdEdit size={18} />
                  Update
                </button>
                <button
                  onClick={() => handleDeleteMeeting(selectedMeeting.id)}
                  className="backdrop-blur-sm bg-red-500/20 border border-red-500/50 px-4 py-2 rounded-lg text-red-300 hover:bg-red-500/30 transition-all flex items-center gap-2"
                >
                  <MdDelete size={18} />
                  Delete
                </button>
                <button
                  onClick={() => {
                    setShowMeetingModal(false);
                    setSelectedMeeting(null);
                  }}
                  className="text-white/70 hover:text-white"
                >
                  <MdClose size={24} />
                </button>
              </div>
            </div>
            
            <div className="space-y-6">
              <div className="flex gap-2 flex-wrap">
                {selectedMeeting.category && (
                  <span className={`px-3 py-1 rounded-full text-sm font-medium ${getSeverityColor(selectedMeeting.severity)}`}>
                    {selectedMeeting.category.name || selectedMeeting.category}
                  </span>
                )}
                <span className={`px-3 py-1 rounded-full text-sm font-medium ${getStatusColor(selectedMeeting.status)}`}>
                  {selectedMeeting.status || 'scheduled'}
                </span>
              </div>

              <div>
                <p className="text-purple-400 text-lg font-semibold mb-4">
                  {selectedMeeting.employee?.name || 'Unknown Employee'}
                </p>
                <div className="flex gap-6 text-white/70 text-sm mb-4">
                  {selectedMeeting.meeting_date && (
                    <div className="flex items-center gap-2">
                      <MdCalendarToday size={16} />
                      {formatDate(selectedMeeting.meeting_date)}
                    </div>
                  )}
                  {selectedMeeting.meeting_time && (
                    <div className="flex items-center gap-2">
                      <MdSchedule size={16} />
                      {formatTime(selectedMeeting.meeting_time)}
                    </div>
                  )}
                </div>
              </div>

              {selectedMeeting.summary && (
                <div>
                  <h3 className="text-white font-semibold mb-2">Summary</h3>
                  <p className="text-white/80 leading-relaxed">{selectedMeeting.summary}</p>
                </div>
              )}

              {selectedMeeting.talking_points && (
                <div>
                  <h3 className="text-white font-semibold mb-2">Talking Points</h3>
                  <p className="text-white/80 leading-relaxed">{selectedMeeting.talking_points}</p>
                </div>
              )}

              {selectedMeeting.decisions && (
                <div>
                  <h3 className="text-white font-semibold mb-2">Decisions</h3>
                  <p className="text-white/80 leading-relaxed">{selectedMeeting.decisions}</p>
                </div>
              )}

              {selectedMeeting.follow_up_date && (
                <div className="flex items-center gap-2 text-orange-400">
                  <MdSchedule size={20} />
                  <span>Follow-up scheduled: {formatDate(selectedMeeting.follow_up_date)}</span>
                </div>
              )}

              {selectedMeeting.hr_notes && selectedMeeting.hr_notes.length > 0 && (
                <div>
                  <h3 className="text-white font-semibold mb-2">HR Confidential Notes</h3>
                  {selectedMeeting.hr_notes.map((note, idx) => (
                    <div key={idx} className="backdrop-blur-sm bg-yellow-500/10 border border-yellow-500/30 rounded-lg p-3 mb-2">
                      <p className="text-yellow-200 text-sm">{note.note}</p>
                      <p className="text-yellow-300/70 text-xs mt-1">
                        {formatDate(note.created_at)}
                      </p>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </GlassCard>
        </div>
      )}
    </div>
  );
};

export default HRDashboard;

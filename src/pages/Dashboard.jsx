import React from 'react';
import API from '../api.js';
import StatCard from '../components/StatCard.jsx';
import TaskCard from '../components/TaskCard.jsx';
import { CheckSquare, Calendar, Clock, Target } from 'lucide-react';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';

const Dashboard = () => {
  const [stats, setStats] = React.useState(null);
  const [tasks, setTasks] = React.useState([]);
  const [loadingStats, setLoadingStats] = React.useState(true);
  const [loadingTasks, setLoadingTasks] = React.useState(true);
  const [toast, setToast] = React.useState(null);
  const showToast = (msg, type = 'success') => {
    setToast({ msg, type });
    setTimeout(() => setToast(null), 3000);
  };
  React.useEffect(() => {
    const fetchStats = async () => {
      try {
        const res = await API.get('/stats/summary');
        setStats(res.data);
      } catch (err) {
        showToast('Failed to load stats', 'error');
      } finally {
        setLoadingStats(false);
      }
    };
    const fetchTasks = async () => {
      try {
        const res = await API.get('/tasks');
        const items = res.data.items || [];
        setTasks(items.slice(0, 5));
      } catch (err) {
        showToast('Failed to load tasks', 'error');
      } finally {
        setLoadingTasks(false);
      }
    };
    fetchStats();
    fetchTasks();
  }, []);
  const chartData = [
    { month: 'Jan', total: 840 },
    { month: 'Feb', total: 720 },
    { month: 'Mar', total: 1100 },
    { month: 'Apr', total: 890 },
    { month: 'May', total: 1240 },
    { month: 'Jun', total: 980 },
  ];
  return (
    <div className="space-y-6">
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {loadingStats ? (
          <div className="animate-pulse space-y-2">
            {[...Array(4)].map((_, i) => (
              <div key={i} className="h-24 bg-slate-200 dark:bg-slate-700 rounded-xl" />
            ))}
          </div>
        ) : (
          <>
            <StatCard label="Total Tasks" value={stats.total_tasks} change="+5%" Icon={CheckSquare} />
            <StatCard label="Completed" value={stats.completed_tasks} change="+8%" Icon={Calendar} />
            <StatCard label="Pending" value={stats.pending_tasks} change="-2%" Icon={Clock} />
            <StatCard label="Overdue" value={stats.overdue_tasks} change="+1%" Icon={Target} />
          </>
        )}
      </div>
      <div className="bg-white dark:bg-slate-800 rounded-xl border border-slate-100 dark:border-slate-700 p-5">
        <h3 className="font-semibold text-slate-900 dark:text-white mb-4">Monthly Overview</h3>
        <ResponsiveContainer width="100%" height={240}>
          <AreaChart data={chartData}>
            <defs>
              <linearGradient id="colorTotal" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#6366f1" stopOpacity={0.15} />
                <stop offset="95%" stopColor="#6366f1" stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
            <XAxis dataKey="month" tick={{ fontSize: 12, fill: '#94a3b8' }} axisLine={false} tickLine={false} />
            <YAxis tick={{ fontSize: 12, fill: '#94a3b8' }} axisLine={false} tickLine={false} />
            <Tooltip contentStyle={{ background: '#1e293b', border: 'none', borderRadius: '8px', color: '#f1f5f9' }} />
            <Area type="monotone" dataKey="total" stroke="#6366f1" strokeWidth={2} fill="url(#colorTotal)" />
          </AreaChart>
        </ResponsiveContainer>
      </div>
      <div className="bg-white dark:bg-slate-800 rounded-xl border border-slate-100 dark:border-slate-700 p-5">
        <h3 className="font-semibold text-slate-900 dark:text-white mb-4">Recent Tasks</h3>
        {loadingTasks ? (
          <div className="animate-pulse space-y-3">
            {[...Array(5)].map((_, i) => (
              <div key={i} className="h-16 bg-slate-200 dark:bg-slate-700 rounded-xl" />
            ))}
          </div>
        ) : tasks.length > 0 ? (
          <div className="space-y-3">
            {tasks.map(task => (
              <TaskCard key={task.id} task={task} />
            ))}
          </div>
        ) : (
          <p className="text-slate-500 dark:text-slate-400">No recent tasks.</p>
        )}
      </div>
      {toast && (
        <div className={`fixed bottom-4 right-4 px-4 py-3 rounded-xl shadow-lg text-sm font-medium text-white z-50 ${toast.type === 'success' ? 'bg-emerald-600' : 'bg-red-600'}`}>
          {toast.msg}
        </div>
      )}
    </div>
  );
};

export default Dashboard;
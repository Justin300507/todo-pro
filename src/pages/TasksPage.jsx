import React from 'react';
import { Plus, Search, ListTodo } from 'lucide-react';
import API from '../api.js';
import TaskCard from '../components/TaskCard.jsx';

const TasksPage = () => {
  const [tasks, setTasks] = React.useState([
    { id: 1, title: 'Launch Q3 campaign', due_date: '2023-09-15', completed: false },
    { id: 2, title: 'Fix login bug', due_date: '2023-08-30', completed: true },
    { id: 3, title: 'Design new onboarding flow', due_date: '2023-09-01', completed: false },
    { id: 4, title: 'Update user permissions', due_date: null, completed: false },
    { id: 5, title: 'Write API documentation', due_date: '2023-09-05', completed: true },
  ]);
  const [search, setSearch] = React.useState('');
  const [loading, setLoading] = React.useState(false);
  const [toast, setToast] = React.useState(null);
  const showToast = (msg, type = 'success') => {
    setToast({ msg, type });
    setTimeout(() => setToast(null), 3000);
  };
  React.useEffect(() => {
    const fetchTasks = async () => {
      setLoading(true);
      try {
        const res = await API.get('/tasks');
        setTasks(res.data.items || []);
      } catch (err) {
        showToast('Failed to load tasks', 'error');
      } finally {
        setLoading(false);
      }
    };
    fetchTasks();
  }, []);
  const filtered = tasks.filter(t => t.title.toLowerCase().includes(search.toLowerCase()));
  return (
    <div className="space-y-4">
      <div className="flex justify-between items-center">
        <h2 className="text-xl font-semibold text-slate-900 dark:text-white flex items-center gap-2">
          <ListTodo size={20} /> Tasks
        </h2>
        <button className="btn-primary flex items-center gap-1.5">
          <Plus size={16} /> Add Task
        </button>
      </div>
      <div className="flex gap-4">
        <div className="flex-1 relative">
          <Search size={16} className="absolute left-3 top-1/2 transform -translate-y-1/2 text-slate-400" />
          <input type="text" placeholder="Search tasks..." value={search} onChange={e => setSearch(e.target.value)} className="input pl-10" />
        </div>
      </div>
      {loading ? (
        <div className="animate-pulse space-y-3">
          {[...Array(5)].map((_, i) => (
            <div key={i} className="h-16 bg-slate-200 dark:bg-slate-700 rounded-xl" />
          ))}
        </div>
      ) : filtered.length > 0 ? (
        <div className="space-y-3">
          {filtered.map(task => (
            <TaskCard key={task.id} task={task} />
          ))}
        </div>
      ) : (
        <div className="text-center py-10 text-slate-500 dark:text-slate-400">
          <ListTodo size={48} className="mx-auto text-slate-300 dark:text-slate-600 mb-4" />
          <p>No results found</p>
        </div>
      )}
      {toast && (
        <div className={`fixed bottom-4 right-4 px-4 py-3 rounded-xl shadow-lg text-sm font-medium text-white z-50 ${toast.type === 'success' ? 'bg-emerald-600' : 'bg-red-600'}`}>
          {toast.msg}
        </div>
      )}
    </div>
  );
};

export default TasksPage;
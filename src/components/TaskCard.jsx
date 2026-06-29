import React from 'react';
import { Calendar, Clock, CheckSquare } from 'lucide-react';

const TaskCard = ({ task }) => (
  <div className="bg-white dark:bg-slate-800 rounded-xl border border-slate-100 dark:border-slate-700 p-4 flex items-center justify-between hover:shadow-sm transition-shadow">
    <div className="flex items-center gap-3">
      <div className="w-9 h-9 rounded-lg bg-indigo-50 dark:bg-indigo-900/30 flex items-center justify-center">
        <CheckSquare className="text-indigo-600" size={18} />
      </div>
      <div>
        <p className="text-sm font-semibold text-slate-900 dark:text-white">{task.title}</p>
        {task.due_date && (
          <p className="text-xs text-slate-500 dark:text-slate-400 flex items-center gap-1">
            <Calendar size={12} /> {new Date(task.due_date).toLocaleDateString()}
          </p>
        )}
      </div>
    </div>
    <span className="text-sm font-bold {task.completed ? 'text-green-600' : 'text-red-600'}">
      {task.completed ? 'Done' : 'Pending'}
    </span>
  </div>
);

export default TaskCard;
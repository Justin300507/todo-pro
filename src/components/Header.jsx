import React from 'react';
import { Sun, Moon } from 'lucide-react';

const Header = () => {
  const [dark, setDark] = React.useState(document.documentElement.classList.contains('dark'));
  React.useEffect(() => {
    document.documentElement.classList.toggle('dark', dark);
  }, [dark]);
  const displayName = localStorage.getItem('display_name') || 'User';
  const today = new Date().toLocaleDateString(undefined, { weekday: 'long', month: 'short', day: 'numeric' });
  return (
    <header className="flex items-center justify-between px-6 py-4 border-b border-slate-200 dark:border-slate-700">
      <div>
        <h1 className="text-xl font-semibold text-slate-900 dark:text-white">Hello, {displayName}</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">{today}</p>
      </div>
      <button onClick={() => setDark(d => !d)} className="p-2 rounded-lg text-slate-500 hover:bg-slate-100 dark:hover:bg-slate-700 transition-colors">
        {dark ? <Sun size={18} /> : <Moon size={18} />}
      </button>
    </header>
  );
};

export default Header;
import React from 'react';
import { NavLink } from 'react-router-dom';
import { 
  LayoutDashboard, 
  UploadCloud, 
  Settings, 
  BookOpen, 
  BarChart3, 
  X,
  BrainCircuit,
  HelpCircle
} from 'lucide-react';

interface SidebarProps {
  isOpen: boolean;
  onClose: () => void;
}

export const Sidebar: React.FC<SidebarProps> = ({ isOpen, onClose }) => {
  const menuItems = [
    { name: 'Dashboard', path: '/dashboard', icon: <LayoutDashboard size={18} /> },
    { name: 'Upload Material', path: '/upload', icon: <UploadCloud size={18} /> },
    { name: 'Create Quiz', path: '/quiz/config', icon: <Settings size={18} /> },
    { name: 'Practice Questions', path: '/practice', icon: <HelpCircle size={18} /> },
    { name: 'Flashcards', path: '/flashcards', icon: <BookOpen size={18} /> },
    { name: 'Analytics', path: '/analytics', icon: <BarChart3 size={18} /> },
  ];

  const sidebarClasses = `
    fixed inset-y-0 left-0 z-40 w-64 bg-slate-900 border-r border-slate-800 text-slate-300 flex flex-col justify-between transition-transform duration-300 transform
    md:translate-x-0 md:static md:h-[calc(100vh-61px)]
    ${isOpen ? 'translate-x-0' : '-translate-x-full'}
  `;

  return (
    <>
      {/* Mobile overlay */}
      {isOpen && (
        <div
          onClick={onClose}
          className="fixed inset-0 z-30 bg-slate-950/40 backdrop-blur-sm md:hidden"
        />
      )}

      <aside className={sidebarClasses}>
        <div className="flex-1 py-6 px-4 space-y-7">
          {/* Mobile Header */}
          <div className="flex items-center justify-between md:hidden pb-4 border-b border-slate-800">
            <div className="flex items-center gap-2 text-white">
              <BrainCircuit size={20} className="text-brand-400" />
              <span className="font-black text-sm tracking-tight font-display">QuizAI Menu</span>
            </div>
            <button
              type="button"
              onClick={onClose}
              className="p-1.5 text-slate-400 hover:text-white rounded-lg cursor-pointer"
            >
              <X size={18} />
            </button>
          </div>

          {/* Navigation Links */}
          <nav className="space-y-1.5">
            {menuItems.map((item) => (
              <NavLink
                key={item.name}
                to={item.path}
                onClick={onClose}
                className={({ isActive }) =>
                  `flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-semibold transition-all duration-200 ${
                    isActive
                      ? 'bg-brand-500 text-white shadow-md shadow-brand-500/20'
                      : 'hover:bg-slate-800/60 hover:text-slate-100 text-slate-400'
                  }`
                }
              >
                {item.icon}
                <span>{item.name}</span>
              </NavLink>
            ))}
          </nav>
        </div>

        <div className="p-4 border-t border-slate-800 bg-slate-950/20 text-center">
          <p className="text-[10px] text-slate-500 font-bold uppercase tracking-wider">
            v1.0 Hackathon Build
          </p>
        </div>
      </aside>
    </>
  );
};

export default Sidebar;

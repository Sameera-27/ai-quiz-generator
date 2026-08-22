import React from 'react';
import { Menu, LogOut, BookOpen, BrainCircuit } from 'lucide-react';
import type { User } from '../types';

interface NavbarProps {
  user?: User | null;
  onLogout?: () => void;
  onMobileMenuToggle?: () => void;
}

export const Navbar: React.FC<NavbarProps> = ({
  user,
  onLogout,
  onMobileMenuToggle,
}) => {
  return (
    <header className="sticky top-0 z-30 w-full bg-white/80 backdrop-blur-md border-b border-slate-100 px-4 md:px-8 py-3 flex items-center justify-between">
      <div className="flex items-center gap-3">
        {onMobileMenuToggle && (
          <button
            type="button"
            onClick={onMobileMenuToggle}
            className="p-2 text-slate-500 hover:bg-slate-100 rounded-lg md:hidden cursor-pointer"
            aria-label="Toggle menu"
          >
            <Menu size={20} />
          </button>
        )}
        <div className="flex items-center gap-2 text-brand-500">
          <div className="p-1.5 bg-brand-500 text-white rounded-xl">
            <BrainCircuit size={20} className="animate-pulse" />
          </div>
          <span className="text-lg font-black tracking-tight font-display text-slate-800">
            Quiz<span className="text-brand-500">AI</span>
          </span>
        </div>
      </div>

      <div className="flex items-center gap-4">
        {user ? (
          <div className="flex items-center gap-3">
            <div className="text-right hidden sm:block">
              <p className="text-xs font-bold text-slate-800 leading-none">{user.name}</p>
              <p className="text-[10px] text-slate-400 font-medium mt-0.5">{user.email}</p>
            </div>
            <img
              src={user.avatarUrl}
              alt={user.name}
              className="w-9 h-9 rounded-xl border border-slate-100 object-cover"
            />
            {onLogout && (
              <button
                type="button"
                onClick={onLogout}
                className="p-2 text-slate-400 hover:text-red-500 hover:bg-red-50 rounded-lg transition-colors cursor-pointer"
                title="Sign Out"
              >
                <LogOut size={16} />
              </button>
            )}
          </div>
        ) : (
          <div className="flex items-center gap-2 text-xs font-bold text-slate-500">
            <BookOpen size={16} className="text-brand-500" />
            <span>Hackathon Sandbox Mode</span>
          </div>
        )}
      </div>
    </header>
  );
};

export default Navbar;

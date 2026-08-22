import React from 'react';

interface LoadingSpinnerProps {
  size?: 'sm' | 'md' | 'lg';
  fullPage?: boolean;
  message?: string;
}

export const LoadingSpinner: React.FC<LoadingSpinnerProps> = ({
  size = 'md',
  fullPage = false,
  message = 'Loading content...',
}) => {
  const sizeClasses = {
    sm: 'h-6 w-6 border-2',
    md: 'h-10 w-10 border-3',
    lg: 'h-16 w-16 border-4',
  };

  const containerClasses = fullPage
    ? 'fixed inset-0 bg-slate-50/80 backdrop-blur-sm flex flex-col items-center justify-center z-50'
    : 'flex flex-col items-center justify-center p-8 w-full';

  return (
    <div className={containerClasses}>
      <div
        className={`animate-spin rounded-full border-brand-100 border-t-brand-500 ${sizeClasses[size]}`}
        role="status"
        aria-label={message}
      />
      {message && (
        <p className="mt-4 text-sm font-medium text-slate-500 font-sans animate-pulse">
          {message}
        </p>
      )}
    </div>
  );
};

export default LoadingSpinner;

import React from 'react';
import { AlertCircle } from 'lucide-react';
import Button from './Button';

interface ErrorMessageProps {
  title?: string;
  message: string;
  onRetry?: () => void;
  className?: string;
}

export const ErrorMessage: React.FC<ErrorMessageProps> = ({
  title = 'Something went wrong',
  message,
  onRetry,
  className = '',
}) => {
  return (
    <div className={`p-4 md:p-6 bg-red-50 border border-red-100 rounded-xl text-red-800 flex items-start gap-4 shadow-sm ${className}`}>
      <div className="p-2 bg-red-100 rounded-lg text-red-600 shrink-0">
        <AlertCircle size={20} />
      </div>
      <div className="flex-1 space-y-1">
        <h4 className="font-semibold text-sm md:text-base font-display">{title}</h4>
        <p className="text-xs md:text-sm text-red-600">{message}</p>
        {onRetry && (
          <div className="pt-3">
            <Button variant="danger" size="sm" onClick={onRetry}>
              Try Again
            </Button>
          </div>
        )}
      </div>
    </div>
  );
};

export default ErrorMessage;

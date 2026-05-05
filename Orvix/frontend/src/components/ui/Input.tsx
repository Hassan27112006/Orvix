import React, { forwardRef } from 'react';

interface InputProps extends React.InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  error?: string;
  icon?: React.ReactNode;
}

export const Input = forwardRef<HTMLInputElement, InputProps>(
  ({ label, error, icon, className = '', ...props }, ref) => {
    return (
      <div className="w-full flex flex-col gap-1.5">
        {label && <label className="text-sm text-gray-400 font-medium">{label}</label>}
        <div className="relative">
          <input
            ref={ref}
            className={`w-full bg-[#111113]/80 border border-white/10 rounded-lg px-4 py-2.5 text-sm 
              text-white placeholder:text-gray-600 focus:outline-none focus:border-purple-500 
              focus:ring-1 focus:ring-purple-500 transition-all
              ${icon ? 'pl-10' : ''} ${error ? 'border-red-500 focus:border-red-500 focus:ring-red-500' : ''}
              ${className}`}
            {...props}
          />
          {icon && (
            <div className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-500">
              {icon}
            </div>
          )}
        </div>
        {error && <span className="text-xs text-red-500">{error}</span>}
      </div>
    );
  }
);
Input.displayName = 'Input';

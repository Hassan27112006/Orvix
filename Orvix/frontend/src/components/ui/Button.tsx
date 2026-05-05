import React from 'react';

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'ghost';
  size?: 'sm' | 'md' | 'lg';
  fullWidth?: boolean;
  children: React.ReactNode;
}

export function Button({ 
  variant = 'primary', 
  size = 'md', 
  fullWidth = false,
  className = '', 
  children, 
  ...props 
}: ButtonProps) {
  // We utilize the exact classes from our global design system.
  const baseClass = variant === 'primary' ? 'btn-primary' : 
                    variant === 'secondary' ? 'btn-secondary' : 
                    'px-4 py-2 hover:bg-white/5 rounded-full transition-colors text-sm font-medium';
  
  const sizeClass = size === 'sm' ? 'text-sm px-4 py-1.5' : 
                    size === 'lg' ? 'text-lg px-8 py-3' : '';
  const widthClass = fullWidth ? 'w-full' : '';

  return (
    <button 
      className={`${baseClass} ${sizeClass} ${widthClass} ${className}`}
      {...props}
    >
      {children}
    </button>
  );
}

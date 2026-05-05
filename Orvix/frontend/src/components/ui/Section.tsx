import React from 'react';

interface SectionProps extends React.HTMLAttributes<HTMLElement> {
  children: React.ReactNode;
  containerClassName?: string;
  id?: string;
}

export function Section({ children, className = '', containerClassName = '', id, ...props }: SectionProps) {
  return (
    <section id={id} className={`w-full py-24 ${className}`} {...props}>
      <div className={`max-w-7xl mx-auto px-6 overflow-hidden ${containerClassName}`}>
        {children}
      </div>
    </section>
  );
}

import React from 'react';

const Card = React.forwardRef(({
  children,
  className = '',
  variant = 'default',
  hover = false,
  padding = 'md',
  ...props
}, ref) => {
  const baseStyles = 'bg-white rounded-xl border shadow-sm';
  
  const variantStyles = {
    default: 'border-neutral-200',
    elevated: 'border-neutral-100 shadow-lg',
    outlined: 'border-2 border-neutral-300',
    glass: 'bg-white/80 backdrop-blur-lg border-white/20',
  };

  const paddingStyles = {
    none: '',
    sm: 'p-4',
    md: 'p-6',
    lg: 'p-8',
    xl: 'p-10',
  };

  const hoverStyles = hover ? 'hover:shadow-md hover:border-neutral-300 transition-all duration-200' : '';

  return (
    <div
      ref={ref}
      className={`
        ${baseStyles}
        ${variantStyles[variant]}
        ${paddingStyles[padding]}
        ${hoverStyles}
        ${className}
      `}
      {...props}
    >
      {children}
    </div>
  );
});

Card.displayName = 'Card';

const CardHeader = React.forwardRef(({ children, className = '', ...props }, ref) => (
  <div ref={ref} className={`flex flex-col space-y-1.5 mb-6 ${className}`} {...props}>
    {children}
  </div>
));

CardHeader.displayName = 'CardHeader';

const CardTitle = React.forwardRef(({ children, className = '', ...props }, ref) => (
  <h3 ref={ref} className={`text-2xl font-bold text-neutral-900 ${className}`} {...props}>
    {children}
  </h3>
));

CardTitle.displayName = 'CardTitle';

const CardDescription = React.forwardRef(({ children, className = '', ...props }, ref) => (
  <p ref={ref} className={`text-sm text-neutral-600 ${className}`} {...props}>
    {children}
  </p>
));

CardDescription.displayName = 'CardDescription';

const CardContent = React.forwardRef(({ children, className = '', ...props }, ref) => (
  <div ref={ref} className={className} {...props}>
    {children}
  </div>
));

CardContent.displayName = 'CardContent';

const CardFooter = React.forwardRef(({ children, className = '', ...props }, ref) => (
  <div ref={ref} className={`flex items-center pt-6 mt-6 border-t border-neutral-200 ${className}`} {...props}>
    {children}
  </div>
));

CardFooter.displayName = 'CardFooter';

export { Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter };

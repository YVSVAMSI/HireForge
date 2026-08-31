import React from 'react';

const Input = React.forwardRef(({
  type = 'text',
  className = '',
  variant = 'default',
  size = 'md',
  error = false,
  disabled = false,
  leftIcon,
  rightIcon,
  ...props
}, ref) => {
  const baseStyles = 'flex w-full transition-all duration-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed';
  
  const variantStyles = {
    default: 'border border-neutral-300 focus-visible:ring-primary-500 focus:border-primary-500',
    filled: 'bg-neutral-100 border-transparent focus-visible:bg-white focus-visible:ring-primary-500 focus-visible:border-primary-500',
    underline: 'border-0 border-b-2 border-neutral-300 focus-visible:ring-0 focus-visible:border-primary-500 rounded-none px-0',
  };

  const sizeStyles = {
    sm: 'px-3 py-1.5 text-sm',
    md: 'px-4 py-2 text-base',
    lg: 'px-5 py-3 text-lg',
  };

  const errorStyles = error ? 'border-error-500 focus-visible:ring-error-500 focus:border-error-500' : '';
  const roundedStyles = variant !== 'underline' ? 'rounded-lg' : '';

  return (
    <div className="relative">
      {leftIcon && (
        <div className="absolute left-3 top-1/2 -translate-y-1/2 text-neutral-400">
          {leftIcon}
        </div>
      )}
      <input
        ref={ref}
        type={type}
        disabled={disabled}
        className={`
          ${baseStyles}
          ${variantStyles[variant]}
          ${sizeStyles[size]}
          ${errorStyles}
          ${roundedStyles}
          ${leftIcon ? 'pl-10' : ''}
          ${rightIcon ? 'pr-10' : ''}
          ${className}
        `}
        {...props}
      />
      {rightIcon && (
        <div className="absolute right-3 top-1/2 -translate-y-1/2 text-neutral-400">
          {rightIcon}
        </div>
      )}
    </div>
  );
});

Input.displayName = 'Input';

export default Input;

import React from 'react';
import { HiChevronDown } from 'react-icons/hi';

const Select = ({
  id,
  name,
  value,
  onChange,
  label,
  icon: Icon,
  options = [],
  required = false,
  error,
  className = '',
  ...props
}) => {
  return (
    <div className={className}>
      {label && (
        <label htmlFor={id} className="block text-white/90 text-sm font-medium mb-2">
          {label}
        </label>
      )}
      <div className="relative">
        {Icon && (
          <div className="absolute left-4 top-1/2 transform -translate-y-1/2 text-white/60 z-10">
            <Icon size={20} />
          </div>
        )}
        <select
          id={id}
          name={name}
          value={value}
          onChange={onChange}
          required={required}
          className={`w-full ${Icon ? 'pl-12' : 'pl-4'} pr-10 py-3 backdrop-blur-md bg-white/10 border ${error ? 'border-red-400/50' : 'border-white/20'} rounded-lg text-white appearance-none focus:outline-none focus:ring-2 focus:ring-purple-400/50 focus:border-purple-400/50 transition-all cursor-pointer shadow-lg`}
          {...props}
        >
          {options.map((option) => (
            <option
              key={option.value}
              value={option.value}
              className="bg-[#1a1a2e]"
            >
              {option.label}
            </option>
          ))}
        </select>
        <div className="absolute right-4 top-1/2 transform -translate-y-1/2 text-white/60 pointer-events-none z-10">
          <HiChevronDown size={20} />
        </div>
      </div>
      {error && (
        <p className="mt-2 text-sm text-red-400">{error}</p>
      )}
    </div>
  );
};

export default Select;


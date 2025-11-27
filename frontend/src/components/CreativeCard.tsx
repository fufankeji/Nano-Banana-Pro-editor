import { Sparkles } from 'lucide-react';

interface CreativeCardProps {
  title: string;
  description: string;
  image: string;
  index: number;
  disabled?: boolean;
  onClick?: () => void;
}

export function CreativeCard({ title, description, image, index, disabled = false, onClick }: CreativeCardProps) {
  return (
    <button 
      className={`group relative bg-[#141414] rounded-xl border border-gray-800 overflow-hidden transition-all duration-300 opacity-0 animate-fadeIn ${
        disabled 
          ? 'cursor-not-allowed opacity-50' 
          : 'hover:border-green-600 hover:scale-[1.02]'
      }`}
      style={{ 
        animationDelay: `${index * 100}ms`,
        animationFillMode: 'forwards'
      }}
      onClick={disabled ? undefined : onClick}
      disabled={disabled}
    >
      {/* Card Layout: Left Text, Right Image */}
      <div className="flex items-center gap-6 p-6">
        {/* Text Content */}
        <div className="flex-1 text-left">
          {/* Create Badge */}
          <div className="flex items-center gap-1.5 mb-4">
            <Sparkles className={`w-3.5 h-3.5 ${disabled ? 'text-gray-600' : 'text-green-500 animate-pulse'}`} />
            <span className={`text-xs ${disabled ? 'text-gray-600' : 'text-green-500'}`}>
              {disabled ? '即将推出' : '创建'}
            </span>
          </div>

          {/* Title */}
          <h3 className="mb-2">
            {title}
          </h3>

          {/* Description */}
          <p className="text-xs text-gray-500">
            {description}
          </p>
        </div>

        {/* Image Preview */}
        <div className="relative rounded-lg overflow-hidden w-40 h-40 flex-shrink-0 bg-gray-900">
          {/* Animated gradient border effect */}
          {!disabled && (
            <div className="absolute inset-0 bg-gradient-to-r from-green-500/20 via-blue-500/20 to-purple-500/20 animate-shimmer opacity-0 group-hover:opacity-100 transition-opacity duration-500" />
          )}
          
          <img
            src={image}
            alt={title}
            className={`w-full h-full object-cover relative z-10 ${
              disabled 
                ? 'grayscale' 
                : 'group-hover:scale-110 group-hover:rotate-1 transition-all duration-500'
            }`}
          />
          
          {/* Floating effect overlay */}
          {!disabled && (
            <div className="absolute inset-0 bg-gradient-to-t from-black/30 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-300 z-20" />
          )}
        </div>
      </div>

      {/* Animated shine effect */}
      {!disabled && (
        <div className="absolute inset-0 opacity-0 group-hover:opacity-100 transition-opacity duration-500">
          <div className="absolute inset-0 bg-gradient-to-r from-transparent via-white/5 to-transparent -translate-x-full group-hover:translate-x-full transition-transform duration-1000 animate-shine" />
        </div>
      )}

      {/* Hover Effect Overlay */}
      {!disabled && (
        <div className="absolute inset-0 bg-gradient-to-r from-green-600/0 via-green-600/5 to-green-600/0 opacity-0 group-hover:opacity-100 transition-opacity duration-500 pointer-events-none" />
      )}
    </button>
  );
}
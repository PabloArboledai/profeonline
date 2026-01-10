import React from 'react';

interface FeatureCardProps {
  feature: {
    id: string;
    name: string;
    category: string;
    icon: string;
  };
  onClick?: () => void;
}

export const FeatureCard: React.FC<FeatureCardProps> = ({ feature, onClick }) => {
  return (
    <button
      onClick={onClick}
      className="card text-center hover:border-primary-300 border-2 border-transparent transition-all group"
    >
      <div className="text-4xl mb-3 group-hover:scale-110 transition-transform">
        {feature.icon}
      </div>
      <h3 className="font-semibold text-gray-900 group-hover:text-primary-600 transition-colors">
        {feature.name}
      </h3>
      <p className="text-sm text-gray-500 mt-1">{feature.category}</p>
    </button>
  );
};

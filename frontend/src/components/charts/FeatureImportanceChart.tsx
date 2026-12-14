import React from 'react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from 'recharts';

interface FeatureImportanceChartProps {
  importances: Record<string, number>;
  height?: number;
}

export const FeatureImportanceChart: React.FC<FeatureImportanceChartProps> = ({
  importances,
  height = 280,
}) => {
  if (!importances || Object.keys(importances).length === 0) return null;

  const data = Object.entries(importances)
    .map(([feature, weight]) => ({
      feature: feature.replace(/_/g, ' '),
      weight: Math.round(weight * 1000) / 1000,
    }))
    .sort((a, b) => a.weight - b.weight);

  return (
    <div style={{ width: '100%', height }}>
      <ResponsiveContainer width="100%" height="100%">
        <BarChart
          layout="vertical"
          data={data}
          margin={{ top: 10, right: 30, left: 20, bottom: 0 }}
        >
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" horizontal={false} />
          <XAxis type="number" stroke="#647381" fontSize={11} tickLine={false} />
          <YAxis
            type="category"
            dataKey="feature"
            stroke="#647381"
            fontSize={11}
            tickLine={false}
            width={120}
          />
          <Tooltip
            contentStyle={{
              backgroundColor: '#131C25',
              borderColor: 'rgba(255,255,255,0.1)',
              borderRadius: '4px',
              fontSize: '12px',
              color: '#F3F7FA',
            }}
            formatter={(val: any) => [val, 'Importance Weight']}
          />
          <Bar dataKey="weight" fill="#54E6C1" radius={[0, 3, 3, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
};

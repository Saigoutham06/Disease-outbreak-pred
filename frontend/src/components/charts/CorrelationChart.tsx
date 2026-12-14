import React from 'react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  ReferenceLine,
  Cell,
} from 'recharts';
import type { EnvironmentalCorrelation } from '../../types/api';

interface CorrelationChartProps {
  data: EnvironmentalCorrelation[];
  height?: number;
}

export const CorrelationChart: React.FC<CorrelationChartProps> = ({
  data,
  height = 200,
}) => {
  if (!data || data.length === 0) return null;

  const formattedData = data.map((d) => ({
    ...d,
    variableName: d.variable.charAt(0).toUpperCase() + d.variable.slice(1),
  }));

  return (
    <div style={{ width: '100%', height }}>
      <ResponsiveContainer width="100%" height="100%">
        <BarChart
          layout="vertical"
          data={formattedData}
          margin={{ top: 10, right: 30, left: 10, bottom: 0 }}
        >
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" horizontal={false} />
          <XAxis
            type="number"
            domain={[-1, 1]}
            stroke="#647381"
            fontSize={11}
            tickLine={false}
          />
          <YAxis
            type="category"
            dataKey="variableName"
            stroke="#647381"
            fontSize={11}
            tickLine={false}
            width={90}
          />
          <Tooltip
            contentStyle={{
              backgroundColor: '#131C25',
              borderColor: 'rgba(255,255,255,0.1)',
              borderRadius: '4px',
              fontSize: '12px',
              color: '#F3F7FA',
            }}
            formatter={(val: any) => [val, 'Pearson r']}
          />
          <ReferenceLine x={0} stroke="#647381" strokeWidth={1} />
          <Bar dataKey="correlation_with_cases" radius={[0, 3, 3, 0]}>
            {formattedData.map((entry, index) => (
              <Cell
                key={`cell-${index}`}
                fill={entry.correlation_with_cases >= 0 ? '#54E6C1' : '#FF5E5B'}
              />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
};

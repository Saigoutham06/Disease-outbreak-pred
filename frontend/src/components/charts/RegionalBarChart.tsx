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
import type { LocationSummary } from '../../types/api';

interface RegionalBarChartProps {
  data: LocationSummary[];
  height?: number;
}

export const RegionalBarChart: React.FC<RegionalBarChartProps> = ({
  data,
  height = 320,
}) => {
  if (!data || data.length === 0) return null;

  return (
    <div style={{ width: '100%', height }}>
      <ResponsiveContainer width="100%" height="100%">
        <BarChart
          data={data}
          margin={{ top: 10, right: 10, left: -10, bottom: 25 }}
        >
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" />
          <XAxis
            dataKey="location"
            stroke="#647381"
            fontSize={11}
            tickLine={false}
            angle={-30}
            textAnchor="end"
            interval={0}
          />
          <YAxis stroke="#647381" fontSize={11} tickLine={false} />
          <Tooltip
            contentStyle={{
              backgroundColor: '#131C25',
              borderColor: 'rgba(255,255,255,0.1)',
              borderRadius: '4px',
              fontSize: '12px',
              color: '#F3F7FA',
            }}
            formatter={(value: any) => [`${value} cases`, 'Total Cases']}
            labelStyle={{ color: '#98A7B5', fontWeight: 600 }}
          />
          <Bar
            dataKey="total_cases"
            name="Cumulative Cases"
            fill="#54E6C1"
            radius={[3, 3, 0, 0]}
          />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
};

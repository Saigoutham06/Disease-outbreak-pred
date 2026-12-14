import React from 'react';
import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  Legend,
} from 'recharts';
import type { TimeSeriesPoint } from '../../types/api';

interface TimeSeriesChartProps {
  data: TimeSeriesPoint[];
  overlayCovariate?: 'temperature' | 'rainfall' | 'humidity' | null;
  height?: number;
}

export const TimeSeriesChart: React.FC<TimeSeriesChartProps> = ({
  data,
  overlayCovariate = null,
  height = 340,
}) => {
  if (!data || data.length === 0) return null;

  const covariateConfig: Record<
    string,
    { name: string; color: string; unit: string; axisId: string }
  > = {
    temperature: { name: 'Temperature', color: '#F4B942', unit: '°C', axisId: 'covariate' },
    rainfall: { name: 'Rainfall', color: '#70A7FF', unit: 'mm', axisId: 'covariate' },
    humidity: { name: 'Humidity', color: '#38BDF8', unit: '%', axisId: 'covariate' },
  };

  const activeOverlay = overlayCovariate ? covariateConfig[overlayCovariate] : null;

  return (
    <div style={{ width: '100%', height }}>
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={data} margin={{ top: 10, right: 20, left: -10, bottom: 0 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.06)" />
          <XAxis
            dataKey="date"
            stroke="#647381"
            fontSize={11}
            tickLine={false}
            tickFormatter={(val: string) => val.slice(5)} // MM-DD
          />
          <YAxis
            yAxisId="cases"
            stroke="#647381"
            fontSize={11}
            tickLine={false}
            label={{ value: 'Cases', angle: -90, position: 'insideLeft', fill: '#98A7B5', fontSize: 11 }}
          />
          {activeOverlay && (
            <YAxis
              yAxisId="covariate"
              orientation="right"
              stroke="#647381"
              fontSize={11}
              tickLine={false}
              label={{
                value: `${activeOverlay.name} (${activeOverlay.unit})`,
                angle: 90,
                position: 'insideRight',
                fill: activeOverlay.color,
                fontSize: 11,
              }}
            />
          )}
          <Tooltip
            contentStyle={{
              backgroundColor: '#131C25',
              borderColor: 'rgba(255,255,255,0.1)',
              borderRadius: '4px',
              fontSize: '12px',
              color: '#F3F7FA',
            }}
            labelStyle={{ color: '#98A7B5', fontWeight: 600, marginBottom: '4px' }}
          />
          <Legend
            wrapperStyle={{ fontSize: '11px', paddingTop: '10px' }}
            formatter={(value) => <span style={{ color: '#98A7B5' }}>{value}</span>}
          />
          <Line
            yAxisId="cases"
            type="monotone"
            dataKey="cases"
            name="Reported Cases"
            stroke="#54E6C1"
            strokeWidth={2.5}
            dot={{ r: 2.5, fill: '#54E6C1' }}
            activeDot={{ r: 5, fill: '#FFFFFF', stroke: '#54E6C1' }}
          />
          {activeOverlay && (
            <Line
              yAxisId="covariate"
              type="monotone"
              dataKey={overlayCovariate!}
              name={`${activeOverlay.name} (${activeOverlay.unit})`}
              stroke={activeOverlay.color}
              strokeWidth={1.5}
              strokeDasharray="4 4"
              dot={false}
            />
          )}
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
};

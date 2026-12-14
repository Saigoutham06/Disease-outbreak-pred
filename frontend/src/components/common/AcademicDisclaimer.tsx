import React from 'react';
import { ShieldCheck } from 'lucide-react';

export const AcademicDisclaimer: React.FC = () => {
  return (
    <div className="mt-8 pt-4 border-t border-border-subtle flex items-start gap-2.5 text-text-muted text-[11px] leading-relaxed">
      <ShieldCheck className="w-4 h-4 text-text-muted shrink-0 mt-0.5" />
      <div>
        <span className="font-semibold text-text-secondary">Academic Prototype & Research Notice:</span>{' '}
        This system is an academic predictive analytics prototype developed for epidemiological exploration,
        meteorological correlation analysis, and dynamic dataset schema adaptation. It is explicitly not
        intended for medical diagnosis, clinical triage, or official public-health decision-making.
      </div>
    </div>
  );
};

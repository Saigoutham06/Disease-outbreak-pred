import React from 'react';
import { AppProvider, useApp } from './context/AppContext';
import { AppShell } from './components/layout/AppShell';
import { OverviewView } from './views/OverviewView';
import { AnalyticsView } from './views/AnalyticsView';
import { GeographicRiskView } from './views/GeographicRiskView';
import { PredictionsView } from './views/PredictionsView';
import { ModelsView } from './views/ModelsView';
import { PathogenIntelligenceView } from './views/PathogenIntelligenceView';
import { DatasetLabView } from './views/DatasetLabView';
import { DataLineageView } from './views/DataLineageView';
import { AboutView } from './views/AboutView';

const MainWorkspace: React.FC = () => {
  const { activeNav } = useApp();

  switch (activeNav) {
    case 'Overview':
      return <OverviewView />;
    case 'Analytics':
      return <AnalyticsView />;
    case 'Geographic Risk':
      return <GeographicRiskView />;
    case 'Predictions':
      return <PredictionsView />;
    case 'Pathogen Intelligence':
      return <PathogenIntelligenceView />;
    case 'Models':
      return <ModelsView />;
    case 'Dataset Lab':
      return <DatasetLabView />;
    case 'Data Lineage':
      return <DataLineageView />;
    case 'About':
      return <AboutView />;
    default:
      return <OverviewView />;
  }
};

export const App: React.FC = () => {
  return (
    <AppProvider>
      <AppShell>
        <MainWorkspace />
      </AppShell>
    </AppProvider>
  );
};

export default App;

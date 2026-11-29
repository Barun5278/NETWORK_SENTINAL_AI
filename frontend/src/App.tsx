import React, { useState } from 'react';
import { Layout } from './components/layout/Layout';
import { PageId } from './types';
import { OverviewPage } from './pages/OverviewPage';
import { NetworkMonitorPage } from './pages/NetworkMonitorPage';
import { ThreatDetectionPage } from './pages/ThreatDetectionPage';
import { AttackAnalysisPage } from './pages/AttackAnalysisPage';
import { ForecastCenterPage } from './pages/ForecastCenterPage';
import { AlertCenterPage } from './pages/AlertCenterPage';
import { ModelPerformancePage } from './pages/ModelPerformancePage';
import { PredictionLabPage } from './pages/PredictionLabPage';
import { ToastProvider } from './components/common/Toast';
import { OnboardingModal } from './components/common/OnboardingModal';
import { ThemeProvider } from './context/ThemeContext';

export const App: React.FC = () => {
  const [activePage, setActivePage] = useState<PageId>('overview');
  const [isOnboardingOpen, setIsOnboardingOpen] = useState<boolean>(() => {
    try {
      return !localStorage.getItem('sentinel_onboarded_dismissed');
    } catch {
      return false;
    }
  });

  const handleCloseOnboarding = () => {
    setIsOnboardingOpen(false);
    try {
      localStorage.setItem('sentinel_onboarded_dismissed', 'true');
    } catch {
      // ignore
    }
  };

  const renderActivePage = () => {
    switch (activePage) {
      case 'overview': return <OverviewPage onNavigate={setActivePage} />;
      case 'network-monitor': return <NetworkMonitorPage />;
      case 'threat-detection': return <ThreatDetectionPage />;
      case 'attack-analysis': return <AttackAnalysisPage />;
      case 'forecast-center': return <ForecastCenterPage />;
      case 'alert-center': return <AlertCenterPage />;
      case 'model-performance': return <ModelPerformancePage />;
      case 'prediction-lab': return <PredictionLabPage />;
      default: return <OverviewPage onNavigate={setActivePage} />;
    }
  };

  return (
    <ThemeProvider>
      <ToastProvider>
        <Layout 
          activePage={activePage} 
          onSelectPage={setActivePage} 
          threatCount={6}
          onOpenGuide={() => setIsOnboardingOpen(true)}
        >
          {renderActivePage()}
        </Layout>

        <OnboardingModal
          isOpen={isOnboardingOpen}
          onClose={handleCloseOnboarding}
          onNavigate={(page) => {
            setActivePage(page);
            handleCloseOnboarding();
          }}
        />
      </ToastProvider>
    </ThemeProvider>
  );
};

export default App;

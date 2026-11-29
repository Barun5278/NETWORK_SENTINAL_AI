import React, { useState } from 'react';
import { Sidebar } from './Sidebar';
import { Topbar } from './Topbar';
import { PageId } from '../../types';

interface LayoutProps {
  children: React.ReactNode;
  activePage: PageId;
  onSelectPage: (page: PageId) => void;
  threatCount: number;
  onOpenGuide?: () => void;
}

export const Layout: React.FC<LayoutProps> = ({
  children,
  activePage,
  onSelectPage,
  threatCount,
  onOpenGuide
}) => {
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);

  return (
    <div className="flex h-screen bg-[#0A0D14] text-slate-100 overflow-hidden font-sans">
      {/* Desktop Sidebar */}
      <div className="hidden md:flex shrink-0">
        <Sidebar 
          activePage={activePage} 
          onSelectPage={onSelectPage} 
          threatCount={threatCount} 
          onOpenGuide={onOpenGuide}
          collapsed={collapsed}
          onToggleCollapse={() => setCollapsed(!collapsed)}
        />
      </div>

      {/* Mobile Sidebar Overlay */}
      {mobileOpen && (
        <div className="fixed inset-0 z-40 md:hidden flex">
          <div 
            className="fixed inset-0 bg-black/50 backdrop-blur-sm"
            onClick={() => setMobileOpen(false)}
          />
          <div className="relative z-50 flex">
            <Sidebar 
              activePage={activePage} 
              onSelectPage={(page) => {
                onSelectPage(page);
                setMobileOpen(false);
              }} 
              threatCount={threatCount} 
              onOpenGuide={onOpenGuide}
              collapsed={false}
            />
          </div>
        </div>
      )}

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
        <Topbar 
          activePage={activePage}
          unreadAlertsCount={threatCount} 
          onOpenGuide={onOpenGuide}
          onToggleMobileSidebar={() => setMobileOpen(true)}
        />
        <main className="flex-1 overflow-y-auto p-4 sm:p-6 space-y-6">
          <div className="max-w-[1600px] mx-auto space-y-6">
            {children}
          </div>
        </main>
      </div>
    </div>
  );
};

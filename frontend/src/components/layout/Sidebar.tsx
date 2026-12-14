import React, { useRef } from 'react';
import { useApp, type NavItem } from '../../context/AppContext';
import {
  LayoutDashboard,
  LineChart,
  MapPin,
  Sparkles,
  Dna,
  Cpu,
  Database,
  GitBranch,
  Info,
  Upload,
} from 'lucide-react';

interface NavSection {
  title: string;
  items: {
    label: NavItem;
    icon: React.ElementType;
  }[];
}

const navSections: NavSection[] = [
  {
    title: 'MONITOR',
    items: [
      { label: 'Overview', icon: LayoutDashboard },
      { label: 'Analytics', icon: LineChart },
      { label: 'Geographic Risk', icon: MapPin },
    ],
  },
  {
    title: 'PREDICT',
    items: [
      { label: 'Predictions', icon: Sparkles },
      { label: 'Pathogen Intelligence', icon: Dna },
      { label: 'Models', icon: Cpu },
    ],
  },
  {
    title: 'DATA',
    items: [
      { label: 'Dataset Lab', icon: Database },
      { label: 'Data Lineage', icon: GitBranch },
    ],
  },
  {
    title: 'SYSTEM',
    items: [{ label: 'About', icon: Info }],
  },
];

export const Sidebar: React.FC = () => {
  const { activeNav, setActiveNav, uploadFile, isUploading } = useApp();
  const fileInputRef = useRef<HTMLInputElement>(null);

  const handleQuickUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      await uploadFile(file);
      if (fileInputRef.current) fileInputRef.current.value = '';
    } catch {
      // Error handled via AppContext
    }
  };

  return (
    <aside className="w-64 bg-bg-panel border-r border-border-subtle flex flex-col justify-between select-none shrink-0 h-screen sticky top-0">
      {/* Brand Header */}
      <div>
        <div className="p-5 pb-4 border-b border-border-subtle">
          <div className="flex items-center gap-2">
            <span className="text-xl font-black tracking-tight text-text-primary">
              SMOP
            </span>
            <span className="w-2 h-2 rounded-full bg-accent animate-pulse" />
          </div>
          <div className="text-[10px] font-bold text-text-muted uppercase tracking-widest mt-0.5">
            Epidemiological Intelligence
          </div>
        </div>

        {/* Navigation Sections */}
        <nav className="p-3 space-y-5 overflow-y-auto max-h-[calc(100vh-210px)]">
          {navSections.map((section) => (
            <div key={section.title}>
              <div className="px-3 pb-1.5 text-[10px] font-bold uppercase tracking-wider text-text-muted">
                {section.title}
              </div>
              <div className="space-y-0.5">
                {section.items.map((item) => {
                  const Icon = item.icon;
                  const isActive = activeNav === item.label;
                  return (
                    <button
                      key={item.label}
                      onClick={() => setActiveNav(item.label)}
                      className={`w-full flex items-center gap-2.5 px-3 py-2 rounded text-xs font-medium transition-all ${
                        isActive
                          ? 'bg-accent/15 text-accent border border-accent/30 font-semibold'
                          : 'text-text-secondary hover:text-text-primary hover:bg-bg-workspace border border-transparent'
                      }`}
                    >
                      <Icon className={`w-4 h-4 ${isActive ? 'text-accent' : 'text-text-muted'}`} />
                      <span>{item.label}</span>
                    </button>
                  );
                })}
              </div>
            </div>
          ))}
        </nav>
      </div>

      {/* Quick Ingestion Widget */}
      <div className="p-3 border-t border-border-subtle bg-bg-workspace/50">
        <div className="text-[11px] font-semibold text-text-primary mb-2 flex items-center justify-between">
          <span>Quick Ingestion</span>
          <span className="text-[9px] text-text-muted uppercase font-normal">CSV / XLSX</span>
        </div>
        <input
          type="file"
          ref={fileInputRef}
          onChange={handleQuickUpload}
          accept=".csv,.xlsx,.xls"
          className="hidden"
          id="sidebar-file-upload"
        />
        <label
          htmlFor="sidebar-file-upload"
          className={`flex items-center justify-center gap-2 w-full py-2 px-3 rounded text-xs font-medium border border-dashed border-border-subtle hover:border-accent hover:text-accent cursor-pointer transition-all ${
            isUploading ? 'opacity-50 pointer-events-none' : 'text-text-secondary bg-bg-panel'
          }`}
        >
          {isUploading ? (
            <span className="flex items-center gap-1.5 text-accent">
              <span className="w-2.5 h-2.5 rounded-full border-2 border-accent border-t-transparent animate-spin" />
              Adapting Data...
            </span>
          ) : (
            <span className="flex items-center gap-1.5">
              <Upload className="w-3.5 h-3.5 text-accent" />
              Activate Dataset
            </span>
          )}
        </label>
      </div>
    </aside>
  );
};

import React, { createContext, useContext, useState, useEffect, useCallback, type ReactNode } from 'react';
import type {
  DatasetContext,
  AnalysisResponse,
  ModelInfoResponse,
  User,
  DatasetItem,
  PredictionRecord,
  PathogenIntelligenceResponse,
  PathogenRegistryEntry,
} from '../types/api';
import { checkHealth } from '../api/health';
import { getDatasetContext } from '../api/context';
import { getAnalysis } from '../api/analysis';
import { getModelInfo } from '../api/models';
import { uploadDatasetFile, clearDataset } from '../api/upload';
import * as authApi from '../api/auth';
import { getStoredToken } from '../api/client';
import { getPathogenIntelligence, getPathogenRegistry } from '../api/pathogen';

export type NavItem = 
  | 'Overview'
  | 'Analytics'
  | 'Geographic Risk'
  | 'Predictions'
  | 'Pathogen Intelligence'
  | 'Models'
  | 'Dataset Lab'
  | 'Data Lineage'
  | 'About';

interface AppContextType {
  activeNav: NavItem;
  setActiveNav: (nav: NavItem) => void;
  context: DatasetContext | null;
  analysis: AnalysisResponse | null;
  modelInfo: ModelInfoResponse | null;
  isOnline: boolean;
  isLoading: boolean;
  isRefreshing: boolean;
  isUploading: boolean;
  error: string | null;
  lastUpdated: string | null;
  refreshAll: () => Promise<void>;
  uploadFile: (file: File) => Promise<DatasetContext>;
  resetToMockBaseline: () => Promise<void>;
  clearError: () => void;

  // V4 Authentication & Identity
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
  isAuthModalOpen: boolean;
  setAuthModalOpen: (open: boolean) => void;
  authModalMode: 'login' | 'register';
  setAuthModalMode: (mode: 'login' | 'register') => void;
  openAuthModal: (mode?: 'login' | 'register') => void;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, password: string, fullName?: string) => Promise<void>;
  logout: () => Promise<void>;

  // V4 Workspaces & History
  userDatasets: DatasetItem[];
  predictionHistory: PredictionRecord[];
  fetchUserDatasets: () => Promise<void>;
  deleteDataset: (id: string) => Promise<void>;
  fetchPredictionHistory: () => Promise<void>;

  // V5 Pathogen Intelligence
  pathogenData: PathogenIntelligenceResponse | null;
  pathogenRegistry: PathogenRegistryEntry[];
  selectedPathogenId: string;
  setSelectedPathogenId: (id: string) => void;
  fetchPathogenData: (id?: string) => Promise<void>;

  // V5 Workspace Dataset Activation
  activateDataset: (id: string) => Promise<void>;
}

const AppContext = createContext<AppContextType | undefined>(undefined);

export const AppProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  const [activeNav, setActiveNav] = useState<NavItem>('Overview');
  const [context, setContext] = useState<DatasetContext | null>(null);
  const [analysis, setAnalysis] = useState<AnalysisResponse | null>(null);
  const [modelInfo, setModelInfo] = useState<ModelInfoResponse | null>(null);
  const [isOnline, setIsOnline] = useState<boolean>(true);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [isRefreshing, setIsRefreshing] = useState<boolean>(false);
  const [isUploading, setIsUploading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [lastUpdated, setLastUpdated] = useState<string | null>(null);

  // V4 Auth state
  const [token, setToken] = useState<string | null>(() => getStoredToken());
  const [user, setUser] = useState<User | null>(null);
  const [isAuthModalOpen, setAuthModalOpen] = useState<boolean>(false);
  const [authModalMode, setAuthModalMode] = useState<'login' | 'register'>('login');
  const [userDatasets, setUserDatasets] = useState<DatasetItem[]>([]);
  const [predictionHistory, setPredictionHistory] = useState<PredictionRecord[]>([]);

  // V5 Pathogen State
  const [pathogenData, setPathogenData] = useState<PathogenIntelligenceResponse | null>(null);
  const [pathogenRegistry, setPathogenRegistry] = useState<PathogenRegistryEntry[]>([]);
  const [selectedPathogenId, setSelectedPathogenId] = useState<string>('');

  const openAuthModal = (mode: 'login' | 'register' = 'login') => {
    setAuthModalMode(mode);
    setAuthModalOpen(true);
  };

  const fetchPathogenData = useCallback(async (pathogenId?: string) => {
    try {
      const pid = pathogenId !== undefined ? pathogenId : selectedPathogenId;
      const [intelRes, regRes] = await Promise.all([
        getPathogenIntelligence(pid || undefined),
        getPathogenRegistry(),
      ]);
      setPathogenData(intelRes);
      setPathogenRegistry(regRes);
    } catch (err) {
      console.error('Failed to load pathogen intelligence:', err);
    }
  }, [selectedPathogenId]);

  const fetchAllData = useCallback(async (silent = false) => {
    if (!silent) setIsLoading(true);
    else setIsRefreshing(true);
    setError(null);

    try {
      // 1. Health check
      try {
        const health = await checkHealth();
        setIsOnline(health.status === 'ok');
      } catch {
        setIsOnline(false);
      }

      // 2. Fetch context, analysis, model info, pathogen intelligence
      const [ctxRes, analysisRes, modelRes] = await Promise.all([
        getDatasetContext(),
        getAnalysis(),
        getModelInfo(),
      ]);

      setContext(ctxRes);
      setAnalysis(analysisRes);
      setModelInfo(modelRes);

      try {
        await fetchPathogenData();
      } catch {}

      setLastUpdated(new Date().toLocaleTimeString());
      setIsOnline(true);
    } catch (err: any) {
      console.error('Error fetching system state:', err);
      setError(err.detail || err.message || 'Failed to communicate with FastAPI gateway.');
    } finally {
      setIsLoading(false);
      setIsRefreshing(false);
    }
  }, [fetchPathogenData]);

  const fetchUserDatasets = useCallback(async () => {
    if (!token) return;
    try {
      const res = await authApi.getDatasets();
      setUserDatasets(res.datasets);
    } catch (err) {
      console.error('Failed to load user datasets:', err);
    }
  }, [token]);

  const fetchPredictionHistory = useCallback(async () => {
    if (!token) return;
    try {
      const res = await authApi.getPredictionHistory();
      setPredictionHistory(res.predictions);
    } catch (err) {
      console.error('Failed to load prediction history:', err);
    }
  }, [token]);

  // Initial user resolution if token present
  useEffect(() => {
    const initAuth = async () => {
      const stored = getStoredToken();
      if (stored) {
        try {
          const profile = await authApi.getMe();
          setUser(profile);
          fetchUserDatasets();
          fetchPredictionHistory();
        } catch {
          // Token expired or invalid
          try {
            localStorage.removeItem('smop_token');
          } catch {}
          setToken(null);
          setUser(null);
        }
      }
    };
    initAuth();
  }, [fetchUserDatasets, fetchPredictionHistory]);

  useEffect(() => {
    fetchAllData();
  }, [fetchAllData]);

  const login = async (email: string, password: string): Promise<void> => {
    setError(null);
    try {
      const res = await authApi.login({ email, password });
      try {
        localStorage.setItem('smop_token', res.access_token);
      } catch {}
      setToken(res.access_token);
      setUser(res.user);
      await Promise.all([
        fetchAllData(true),
        fetchUserDatasets(),
        fetchPredictionHistory(),
      ]);
    } catch (err: any) {
      const msg = err.detail || err.message || 'Sign in failed.';
      setError(msg);
      throw err;
    }
  };

  const register = async (email: string, password: string, fullName?: string): Promise<void> => {
    setError(null);
    try {
      const res = await authApi.register({ email, password, full_name: fullName });
      try {
        localStorage.setItem('smop_token', res.access_token);
      } catch {}
      setToken(res.access_token);
      setUser(res.user);
      await Promise.all([
        fetchAllData(true),
        fetchUserDatasets(),
        fetchPredictionHistory(),
      ]);
    } catch (err: any) {
      const msg = err.detail || err.message || 'Registration failed.';
      setError(msg);
      throw err;
    }
  };

  const logout = async (): Promise<void> => {
    try {
      await authApi.logout();
    } catch {}
    try {
      localStorage.removeItem('smop_token');
    } catch {}
    setToken(null);
    setUser(null);
    setUserDatasets([]);
    setPredictionHistory([]);
    await resetToMockBaseline();
  };

  const deleteDataset = async (datasetId: string): Promise<void> => {
    try {
      await authApi.deleteDataset(datasetId);
      await Promise.all([
        fetchUserDatasets(),
        fetchAllData(true),
      ]);
    } catch (err: any) {
      const msg = err.detail || err.message || 'Failed to delete dataset.';
      setError(msg);
      throw err;
    }
  };

  const activateDataset = async (datasetId: string): Promise<void> => {
    setIsLoading(true);
    setError(null);
    try {
      await authApi.activateDataset(datasetId);
      await Promise.all([
        fetchUserDatasets(),
        fetchAllData(true),
      ]);
    } catch (err: any) {
      const msg = err.detail || err.message || 'Failed to activate dataset.';
      setError(msg);
      throw err;
    } finally {
      setIsLoading(false);
    }
  };

  const uploadFile = async (file: File): Promise<DatasetContext> => {
    setIsUploading(true);
    setError(null);
    try {
      const newCtx = await uploadDatasetFile(file);
      // Immediately refetch all system data and datasets to guarantee dynamic precedence
      await Promise.all([
        fetchAllData(true),
        fetchUserDatasets(),
      ]);
      return newCtx;
    } catch (err: any) {
      const msg = err.detail || err.message || 'Dataset upload failed.';
      setError(msg);
      throw err;
    } finally {
      setIsUploading(false);
    }
  };

  const resetToMockBaseline = async () => {
    setIsLoading(true);
    setError(null);
    try {
      await clearDataset();
      await fetchAllData();
      if (token) {
        await fetchUserDatasets();
      }
    } catch (err: any) {
      setError(err.detail || err.message || 'Reset to baseline failed.');
    } finally {
      setIsLoading(false);
    }
  };

  const clearError = () => setError(null);

  return (
    <AppContext.Provider
      value={{
        activeNav,
        setActiveNav,
        context,
        analysis,
        modelInfo,
        isOnline,
        isLoading,
        isRefreshing,
        isUploading,
        error,
        lastUpdated,
        refreshAll: () => fetchAllData(true),
        uploadFile,
        resetToMockBaseline,
        clearError,

        // V4 Auth
        user,
        token,
        isAuthenticated: !!user,
        isAuthModalOpen,
        setAuthModalOpen,
        authModalMode,
        setAuthModalMode,
        openAuthModal,
        login,
        register,
        logout,

        // V4 Workspaces & History
        userDatasets,
        predictionHistory,
        fetchUserDatasets,
        deleteDataset,
        fetchPredictionHistory,

        // V5 Pathogen Intelligence
        pathogenData,
        pathogenRegistry,
        selectedPathogenId,
        setSelectedPathogenId,
        fetchPathogenData,

        // V5 Dataset Activation
        activateDataset,
      }}
    >
      {children}
    </AppContext.Provider>
  );
};

export const useApp = () => {
  const ctx = useContext(AppContext);
  if (!ctx) {
    throw new Error('useApp must be used within an AppProvider');
  }
  return ctx;
};

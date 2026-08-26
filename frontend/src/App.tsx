// App.tsx — Root application with navigation

import { useState, useEffect } from 'react';
import MainPage from './pages/MainPage';
import ComparisonPage from './pages/ComparisonPage';
import { checkHealth } from './services/api';
import { usePipeline } from './hooks/usePipeline';

type Page = 'main' | 'comparison';

export default function App() {
  const [page, setPage] = useState<Page>('main');
  const [health, setHealth] = useState<any>(null);
  // Pipeline state lives here so it persists when navigating to/from ComparisonPage
  const pipeline = usePipeline();

  useEffect(() => {
    checkHealth().then(setHealth).catch(() => setHealth({ status: 'error' }));
  }, []);

  return (
    <div style={{ minHeight: '100vh', background: 'var(--color-bg)' }}>
      {/* Header */}
      <header style={{
        background: 'var(--color-surface)',
        borderBottom: '1px solid var(--color-border)',
        padding: '0 24px',
        height: 60,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        position: 'sticky',
        top: 0,
        zIndex: 100,
      }}>
        {/* Logo + title */}
        <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          <div style={{
            width: 32,
            height: 32,
            background: 'linear-gradient(135deg, #3b82f6, #8b5cf6)',
            borderRadius: 8,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontSize: 16,
          }}>⚡</div>
          <div>
            <div style={{ fontSize: 14, fontWeight: 800, color: 'var(--color-text)', letterSpacing: '-0.01em' }}>
              Agentic CP Framework
            </div>
            <div style={{ fontSize: 10, color: 'var(--color-text-muted)', letterSpacing: '0.05em', textTransform: 'uppercase' }}>
              Automated Reasoning in Competitive Programming
            </div>
          </div>
        </div>

        {/* Nav */}
        <nav style={{ display: 'flex', gap: 4 }}>
          <button
            className={`btn ${page === 'main' ? 'btn-primary' : 'btn-ghost'}`}
            style={{ padding: '6px 16px', fontSize: 13 }}
            onClick={() => setPage('main')}
          >
            Solver
          </button>
          <button
            className={`btn ${page === 'comparison' ? 'btn-primary' : 'btn-ghost'}`}
            style={{ padding: '6px 16px', fontSize: 13 }}
            onClick={() => setPage('comparison')}
          >
            Framework vs LLM
          </button>
        </nav>

        {/* Health status */}
        {health && (
          <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            <div style={{
              width: 8,
              height: 8,
              borderRadius: '50%',
              background: health.status === 'ok' ? 'var(--color-success)' : 'var(--color-error)',
            }} />
            <span style={{ fontSize: 11, color: 'var(--color-text-muted)' }}>
              {health.status === 'ok'
                ? `${health.llm_model} · ${health.knowledge_base_entries} KB entries`
                : 'Backend unreachable'}
            </span>
          </div>
        )}
      </header>

      {/* Main content */}
      <main style={{ padding: '20px 24px', maxWidth: 1400, margin: '0 auto' }}>
        {/* Keep MainPage mounted at all times so pipeline state is never lost */}
        <div style={{ display: page === 'main' ? 'block' : 'none' }}>
          <MainPage onNavigate={p => setPage(p as Page)} pipeline={pipeline} />
        </div>
        {page === 'comparison' && <ComparisonPage />}
      </main>
    </div>
  );
}

// components/StrategyPanel.tsx — Displays Module 2 output

import type { StrategyRetrieval } from '../types/pipeline';

interface Props {
  retrieval: StrategyRetrieval;
}

export default function StrategyPanel({ retrieval }: Props) {
  return (
    <div className="card animate-slide-in">
      <div className="section-title">
        <span>🔍</span> Retrieved Strategies (RAG)
      </div>

      {/* Selected strategy highlight */}
      <div style={{
        background: 'rgba(59,130,246,0.1)',
        border: '1px solid rgba(59,130,246,0.4)',
        borderRadius: 10,
        padding: 14,
      }}>
        <div style={{ fontSize: 11, color: '#60a5fa', fontWeight: 600, letterSpacing: '0.08em', textTransform: 'uppercase', marginBottom: 4 }}>
          Selected Strategy
        </div>
        <div style={{ fontSize: 18, fontWeight: 700, color: 'white', marginBottom: 6 }}>
          {retrieval.selected_strategy}
        </div>
        <div style={{ fontSize: 12, color: 'var(--color-text-dim)', lineHeight: 1.5 }}>
          {retrieval.selection_rationale}
        </div>
      </div>
    </div>
  );
}

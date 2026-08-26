// components/ReasoningPanel.tsx — Displays Module 3 structured plan

import { useState } from 'react';
import type { ReasoningPlan } from '../types/pipeline';

interface Props {
  plan: ReasoningPlan;
}

export default function ReasoningPanel({ plan }: Props) {
  const [showPseudo, setShowPseudo] = useState(false);

  return (
    <div className="card animate-slide-in">
      <div className="section-title">
        <span>🧠</span> Reasoning &amp; Plan
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
        <Section label="Interpretation" text={plan.interpretation} />
        <Section label="Key Observation" text={plan.key_observation} highlight />
        <Section label="Selected Algorithm" text={plan.algorithm} code />
        <Section label="Why It Fits" text={plan.why_algorithm_fits} />

        {plan.state_definition && (
          <Section label="State Definition" text={plan.state_definition} code />
        )}
        {plan.transition && (
          <Section label="Transition / Recurrence" text={plan.transition} code />
        )}

        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10 }}>
          <div style={{ padding: '8px 12px', background: 'var(--color-surface-2)', borderRadius: 8, border: '1px solid var(--color-border)' }}>
            <div style={{ fontSize: 10, color: 'var(--color-text-muted)', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: 4 }}>Time Complexity</div>
            <div style={{ fontFamily: 'JetBrains Mono, monospace', fontSize: 14, color: '#60a5fa', fontWeight: 700 }}>{plan.time_complexity}</div>
          </div>
          <div style={{ padding: '8px 12px', background: 'var(--color-surface-2)', borderRadius: 8, border: '1px solid var(--color-border)' }}>
            <div style={{ fontSize: 10, color: 'var(--color-text-muted)', fontWeight: 600, textTransform: 'uppercase', letterSpacing: '0.05em', marginBottom: 4 }}>Space Complexity</div>
            <div style={{ fontFamily: 'JetBrains Mono, monospace', fontSize: 14, color: '#a78bfa', fontWeight: 700 }}>{plan.space_complexity}</div>
          </div>
        </div>

        {plan.data_structures.length > 0 && (
          <div>
            <div style={{ fontSize: 10, fontWeight: 600, color: 'var(--color-text-dim)', marginBottom: 8, letterSpacing: '0.08em', textTransform: 'uppercase' }}>
              Data Structures
            </div>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
              {plan.data_structures.map((d, i) => (
                <span key={i} className="badge badge-gray">{d}</span>
              ))}
            </div>
          </div>
        )}

        {/* Pseudocode collapsible */}
        {plan.pseudocode && (
          <div>
            <button
              className="btn btn-ghost"
              style={{ padding: '6px 12px', fontSize: 12, marginBottom: 6 }}
              onClick={() => setShowPseudo(!showPseudo)}
            >
              {showPseudo ? '▾' : '▸'} Pseudocode
            </button>
            {showPseudo && (
              <pre style={{
                background: 'var(--color-surface-2)',
                border: '1px solid var(--color-border)',
                borderRadius: 8,
                padding: 14,
                fontSize: 12,
                color: 'var(--color-text)',
                overflow: 'auto',
                lineHeight: 1.6,
                margin: 0,
              }}>
                {plan.pseudocode}
              </pre>
            )}
          </div>
        )}

        {/* Pitfalls */}
        {plan.potential_pitfalls.length > 0 && (
          <div>
            <div style={{ fontSize: 10, fontWeight: 600, color: 'var(--color-warning)', marginBottom: 8, letterSpacing: '0.08em', textTransform: 'uppercase' }}>
              ⚠ Potential Pitfalls
            </div>
            <ul style={{ margin: 0, padding: '0 0 0 16px', color: 'var(--color-text-muted)', fontSize: 12 }}>
              {plan.potential_pitfalls.map((p, i) => <li key={i}>{p}</li>)}
            </ul>
          </div>
        )}
      </div>
    </div>
  );
}

function Section({ label, text, highlight, code }: { label: string; text: string; highlight?: boolean; code?: boolean }) {
  if (!text) return null;
  return (
    <div>
      <div style={{ fontSize: 10, fontWeight: 600, color: 'var(--color-text-dim)', marginBottom: 6, letterSpacing: '0.08em', textTransform: 'uppercase' }}>
        {label}
      </div>
      <div style={{
        background: highlight ? 'rgba(59,130,246,0.08)' : 'var(--color-surface-2)',
        border: `1px solid ${highlight ? 'rgba(59,130,246,0.3)' : 'var(--color-border)'}`,
        borderRadius: 8,
        padding: '8px 12px',
        fontSize: 13,
        color: 'var(--color-text)',
        fontFamily: code ? 'JetBrains Mono, monospace' : undefined,
        lineHeight: 1.6,
      }}>
        {text}
      </div>
    </div>
  );
}

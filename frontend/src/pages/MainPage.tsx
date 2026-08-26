// pages/MainPage.tsx — Primary problem-solving interface

import { useState, useEffect } from 'react';
import type { usePipeline } from '../hooks/usePipeline';
import PipelineVisualizer from '../components/PipelineVisualizer';
import ConstraintPanel from '../components/ConstraintPanel';
import StrategyPanel from '../components/StrategyPanel';
import ReasoningPanel from '../components/ReasoningPanel';
import CodePanel from '../components/CodePanel';
import ValidationPanel from '../components/ValidationPanel';
import { fetchDemos, fetchDemoDetail } from '../services/api';
import type { DemoInfo } from '../types/pipeline';

const PLACEHOLDER = `Example: You are given an array of N integers (1 ≤ N ≤ 200,000). 
Find the maximum sum contiguous subarray.

Input format:
First line: N
Second line: N space-separated integers (-10^9 ≤ a[i] ≤ 10^9)

Output format:
Maximum subarray sum.

Time Limit: 1 second
Memory Limit: 256 MB

Example:
Input:
6
-2 1 -3 4 -1 2 1 -5 4
Output:
6`;

interface Props {
  onNavigate: (page: string) => void;
  pipeline: ReturnType<typeof usePipeline>;
}

export default function MainPage({ onNavigate: _onNavigate, pipeline }: Props) {
  const [statement, setStatement] = useState('');
  const [demos, setDemos] = useState<DemoInfo[]>([]);
  const [selectedDemo, setSelectedDemo] = useState<string | null>(null);
  const [showDemoPanel, setShowDemoPanel] = useState(false);
  const [activeTab, setActiveTab] = useState<'pipeline' | 'logs'>('pipeline');
  const { stages, pipelineState, isRunning, error, solve } = pipeline;

  useEffect(() => {
    fetchDemos().then(setDemos).catch(console.error);
  }, []);

  const handleSolve = () => {
    if (!statement.trim()) return;
    solve(statement, selectedDemo);
  };

  const handleLoadDemo = async (demoId: string) => {
    try {
      const demo = await fetchDemoDetail(demoId);
      setStatement(demo.statement || '');
      setSelectedDemo(demoId);
      setShowDemoPanel(false);
    } catch (e) {
      console.error(e);
    }
  };

  const ps = pipelineState;

  return (
    <div style={{ display: 'flex', gap: 20, height: 'calc(100vh - 80px)', overflow: 'hidden' }}>
      {/* LEFT COLUMN */}
      <div style={{ width: 380, flexShrink: 0, display: 'flex', flexDirection: 'column', gap: 16, overflowY: 'auto', paddingBottom: 20 }}>

        {/* Demo selector */}
        <div style={{ position: 'relative' }}>
          <button
            className="btn btn-secondary"
            style={{ width: '100%', justifyContent: 'center' }}
            onClick={() => setShowDemoPanel(!showDemoPanel)}
          >
            🎯 Demo Problems {showDemoPanel ? '▲' : '▼'}
          </button>
          {showDemoPanel && (
            <div style={{
              position: 'absolute',
              top: 'calc(100% + 4px)',
              left: 0,
              right: 0,
              background: 'var(--color-surface)',
              border: '1px solid var(--color-border-bright)',
              borderRadius: 10,
              zIndex: 50,
              overflow: 'hidden',
            }}>
              {demos.map(demo => (
                <div
                  key={demo.id}
                  onClick={() => handleLoadDemo(demo.id)}
                  style={{
                    padding: '10px 16px',
                    cursor: 'pointer',
                    borderBottom: '1px solid var(--color-border)',
                    transition: 'background 0.15s',
                  }}
                  onMouseEnter={e => (e.currentTarget.style.background = 'var(--color-surface-2)')}
                  onMouseLeave={e => (e.currentTarget.style.background = 'transparent')}
                >
                  <div style={{ fontSize: 13, fontWeight: 600, color: 'var(--color-text)', marginBottom: 2 }}>
                    {demo.title}
                  </div>
                  <div style={{ display: 'flex', gap: 6 }}>
                    <span className="badge badge-blue">{demo.category}</span>
                    <span className="badge badge-gray">{demo.difficulty}</span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Problem input */}
        <div>
          <div className="section-title">Problem Statement</div>
          {selectedDemo && (
            <div style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              marginBottom: 8,
              padding: '6px 10px',
              background: 'rgba(59,130,246,0.1)',
              borderRadius: 6,
            }}>
              <span style={{ fontSize: 11, color: '#60a5fa' }}>📎 Demo loaded</span>
              <button
                onClick={() => { setSelectedDemo(null); setStatement(''); }}
                style={{ background: 'none', border: 'none', color: '#60a5fa', cursor: 'pointer', fontSize: 11 }}
              >
                ✕ Clear
              </button>
            </div>
          )}
          <textarea
            className="problem-input"
            style={{ minHeight: 280 }}
            value={statement}
            onChange={e => setStatement(e.target.value)}
            placeholder={PLACEHOLDER}
          />
        </div>

        {/* Solve button */}
        <button
          className="btn btn-primary"
          style={{ width: '100%', justifyContent: 'center', padding: '14px', fontSize: 15 }}
          onClick={handleSolve}
          disabled={isRunning || !statement.trim()}
        >
          {isRunning ? (
            <span style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
              <span style={{ width: 14, height: 14, borderRadius: '50%', border: '2px solid transparent', borderTopColor: 'white', display: 'inline-block', animation: 'spin-slow 1s linear infinite' }} />
              Analyzing...
            </span>
          ) : '⚡ Analyze & Solve'}
        </button>

        {error && (
          <div style={{
            padding: '10px 14px',
            background: 'rgba(239,68,68,0.1)',
            border: '1px solid rgba(239,68,68,0.3)',
            borderRadius: 8,
            fontSize: 12,
            color: '#f87171',
          }}>
            ✗ {error}
          </div>
        )}

        {/* Pipeline Visualizer */}
        <PipelineVisualizer
          stages={stages}
          currentIteration={ps?.iteration_number || 0}
          isRunning={isRunning}
        />

        {/* Final result badge */}
        {ps?.final_status && ps.final_status !== 'pending' && ps.final_status !== 'running' && (
          <div style={{
            padding: '16px',
            background: ps.final_status === 'pass'
              ? 'rgba(16,185,129,0.1)'
              : 'rgba(239,68,68,0.1)',
            border: `2px solid ${ps.final_status === 'pass' ? 'rgba(16,185,129,0.4)' : 'rgba(239,68,68,0.4)'}`,
            borderRadius: 12,
            textAlign: 'center',
          }}>
            <div style={{ fontSize: 28, marginBottom: 4 }}>
              {ps.final_status === 'pass' ? '✅' : '❌'}
            </div>
            <div style={{ fontSize: 16, fontWeight: 700, color: ps.final_status === 'pass' ? '#34d399' : '#f87171' }}>
              {ps.final_status === 'pass' ? 'Validated Solution' : 'Could Not Validate'}
            </div>
            {ps.elapsed_seconds && (
              <div style={{ fontSize: 12, color: 'var(--color-text-muted)', marginTop: 4 }}>
                {ps.total_iterations} iteration{(ps.total_iterations || 0) !== 1 ? 's' : ''} · {ps.elapsed_seconds}s
              </div>
            )}
          </div>
        )}
      </div>

      {/* RIGHT COLUMN */}
      <div style={{ flex: 1, overflowY: 'auto', paddingBottom: 20, display: 'flex', flexDirection: 'column', gap: 16 }}>

        {/* Tabs */}
        <div className="tab-bar">
          <button className={`tab-btn ${activeTab === 'pipeline' ? 'active' : ''}`} onClick={() => setActiveTab('pipeline')}>
            Pipeline Results
          </button>
          <button className={`tab-btn ${activeTab === 'logs' ? 'active' : ''}`} onClick={() => setActiveTab('logs')}>
            Execution Trace {ps?.pipeline_log?.length ? `(${ps.pipeline_log.length})` : ''}
          </button>
        </div>

        {activeTab === 'pipeline' && (
          <>
            {!ps && !isRunning && (
              <div style={{
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                justifyContent: 'center',
                height: 300,
                color: 'var(--color-text-muted)',
                gap: 12,
              }}>
                <div style={{ fontSize: 48 }}>🔬</div>
                <div style={{ fontSize: 16, fontWeight: 600 }}>Ready to analyze</div>
                <div style={{ fontSize: 13, textAlign: 'center', maxWidth: 300 }}>
                  Paste a competitive programming problem or load a demo, then click Analyze &amp; Solve.
                </div>
              </div>
            )}

            {isRunning && !ps?.constraint_analysis && (
              <div style={{ display: 'flex', alignItems: 'center', gap: 12, padding: 20, color: 'var(--color-text-dim)' }}>
                <span style={{ fontSize: 20, animation: 'spin-slow 2s linear infinite', display: 'inline-block' }}>⟳</span>
                <span>Running constraint analysis...</span>
              </div>
            )}

            {ps?.constraint_analysis && (
              <ConstraintPanel analysis={ps.constraint_analysis as any} />
            )}
            {ps?.strategy_retrieval && (
              <StrategyPanel retrieval={ps.strategy_retrieval as any} />
            )}
            {ps?.reasoning_plan && (
              <ReasoningPanel plan={ps.reasoning_plan as any} />
            )}
            {ps?.generated_code && (
              <CodePanel code={ps.generated_code as any} />
            )}
            {ps?.validation_result && (
              <ValidationPanel
                validation={ps.validation_result as any}
                iterations={ps.iteration_history || []}
              />
            )}
          </>
        )}

        {activeTab === 'logs' && (
          <div className="card">
            <div className="section-title">Execution Trace</div>
            <div style={{ maxHeight: 500, overflowY: 'auto' }}>
              {(ps?.pipeline_log || []).length === 0 ? (
                <div style={{ color: 'var(--color-text-muted)', fontSize: 12 }}>No logs yet...</div>
              ) : (
                (ps?.pipeline_log || []).map((log, i) => (
                  <div key={i} className="log-entry">{log}</div>
                ))
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

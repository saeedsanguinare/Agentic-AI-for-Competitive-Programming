// services/api.ts — API and SSE client

import type { PipelineState } from '../types/pipeline';

const BASE = `${import.meta.env.VITE_API_URL || ''}/api/v1`;

export interface SSECallbacks {
  onEvent: (event: string, data: PipelineState) => void;
  onError: (err: Error) => void;
  onComplete: () => void;
}

export async function startPipeline(
  statement: string,
  sessionId: string,
  demoId: string | null,
  callbacks: SSECallbacks
): Promise<() => void> {
  const controller = new AbortController();

  const response = await fetch(`${BASE}/solve`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      statement,
      session_id: sessionId,
      demo_id: demoId,
    }),
    signal: controller.signal,
  });

  if (!response.ok) {
    const text = await response.text();
    throw new Error(`HTTP ${response.status}: ${text}`);
  }

  const reader = response.body!.getReader();
  const decoder = new TextDecoder();
  let buffer = '';

  (async () => {
    try {
      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n\n');
        buffer = lines.pop() || '';

        for (const chunk of lines) {
          const line = chunk.trim();
          if (!line.startsWith('data:')) continue;
          try {
            const raw = JSON.parse(line.slice(5).trim());
            const event: string = raw.event;
            const data: PipelineState = raw.data || {};
            callbacks.onEvent(event, data);
          } catch (e) {
            console.warn('SSE parse error:', e, line);
          }
        }
      }
      callbacks.onComplete();
    } catch (e: any) {
      if (e?.name !== 'AbortError') {
        callbacks.onError(e);
      }
    }
  })();

  return () => controller.abort();
}

export async function executeCode(sourceCode: string, testInput: string) {
  const res = await fetch(`${BASE}/execute`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ source_code: sourceCode, test_input: testInput }),
  });
  return res.json();
}

export async function fetchDemos() {
  const res = await fetch(`${BASE}/demos`);
  const data = await res.json();
  return data.demos || [];
}

export async function fetchDemoDetail(demoId: string) {
  const res = await fetch(`${BASE}/demo/${demoId}`);
  return res.json();
}

export async function checkHealth() {
  const res = await fetch(`${BASE}/health`);
  return res.json();
}

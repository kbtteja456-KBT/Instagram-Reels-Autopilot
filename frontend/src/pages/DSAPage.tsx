import React, { useEffect, useState } from 'react';
import { api, API_BASE } from '../services/api';

export const DSAPage: React.FC = () => {
  const [problems, setProblems] = useState<any[]>([]);
  const [selected, setSelected] = useState<any>(null);
  const [busy, setBusy] = useState<string | null>(null);
  const [notice, setNotice] = useState<string | null>(null);

  const loadProblems = async () => {
    try {
      const data = await api.dsa.listProblems();
      if (Array.isArray(data)) setProblems(data);
    } catch (e: any) {
      setNotice(`Error loading DSA series: ${e.message}`);
    }
  };

  useEffect(() => {
    loadProblems();
  }, []);

  const openDetail = async (idx: number) => {
    setBusy(`open_${idx}`);
    try {
      const detail = await api.dsa.getDetail(idx);
      setSelected(detail);
    } finally {
      setBusy(null);
    }
  };

  const handleRender = async (idx: number) => {
    setBusy(`ren_${idx}`);
    try {
      await api.dsa.render(idx, false);
      setNotice(`DSA #${idx} render started cleanly.`);
      await loadProblems();
    } catch (e: any) {
      setNotice(`Render error: ${e.message}`);
    } finally {
      setBusy(null);
    }
  };

  const handleApprove = async (idx: number, current: boolean) => {
    setBusy(`app_${idx}`);
    try {
      await api.dsa.approve(idx, !current);
      await loadProblems();
      if (selected?.state?.problem_index === idx) await openDetail(idx);
    } finally {
      setBusy(null);
    }
  };

  return (
    <div className="page-body">
      <div
        className="card"
        style={{
          background: 'linear-gradient(135deg, rgba(14, 52, 122, 0.75), rgba(10, 22, 52, 0.9))',
          border: '1px solid rgba(56, 189, 248, 0.4)',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          gap: '12px',
          flexWrap: 'wrap'
        }}
      >
        <div>
          <h2 style={{ margin: 0, fontSize: '20px', fontWeight: 800 }}>
            Top Tech DSA Daily Reels ({problems.length} Problems • 2/Day in Python)
          </h2>
          <p style={{ margin: '6px 0 0 0', color: '#bae6fd', fontSize: '13px' }}>
            2.5D Isometric Stage • Clickable LeetCode PDFs • Automated Comment-to-DM • Tinglish Karaoke
          </p>
        </div>
        <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
          <a
            href={`${API_BASE}/dsa/pdf/latest`}
            target="_blank"
            rel="noreferrer"
            className="btn btn-primary"
            style={{ textDecoration: 'none' }}
          >
            Download All-60 DSA PDF
          </a>
          <button className="btn btn-secondary" onClick={loadProblems}>Refresh</button>
        </div>
      </div>

      {notice && (
        <div className="card" style={{ borderColor: '#38bdf8', color: '#bae6fd', padding: '10px 14px', fontSize: '13px' }}>
          {notice}
        </div>
      )}

      <div className="card" style={{ overflowX: 'auto' }}>
        <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '13px' }}>
          <thead>
            <tr style={{ borderBottom: '1px solid rgba(255,255,255,0.1)', textAlign: 'left', color: '#94a3b8' }}>
              <th style={{ padding: '10px 8px' }}>#</th>
              <th style={{ padding: '10px 8px' }}>Schedule</th>
              <th style={{ padding: '10px 8px' }}>Problem</th>
              <th style={{ padding: '10px 8px' }}>Companies</th>
              <th style={{ padding: '10px 8px' }}>Video</th>
              <th style={{ padding: '10px 8px' }}>Approval</th>
              <th style={{ padding: '10px 8px' }}>Actions</th>
            </tr>
          </thead>
          <tbody>
            {problems.map((p) => (
              <tr key={p.problem_index} style={{ borderBottom: '1px solid rgba(255,255,255,0.06)' }}>
                <td style={{ padding: '9px 8px', fontWeight: 700, color: '#38bdf8' }}>LC #{p.leetcode_number}</td>
                <td style={{ padding: '9px 8px', color: '#facc15' }}>Day {p.slot_day} • Slot {p.slot_number}</td>
                <td style={{ padding: '9px 8px' }}>
                  <div style={{ fontWeight: 700 }}>{p.title}</div>
                  <div style={{ fontSize: '11.5px', color: '#94a3b8' }}>
                    {p.difficulty} • {p.pattern} ({p.time_complexity})
                    {p.leetcode_url && (
                      <>
                        {' • '}
                        <a href={p.leetcode_url} target="_blank" rel="noreferrer" style={{ color: '#38bdf8' }}>LeetCode</a>
                      </>
                    )}
                  </div>
                </td>
                <td style={{ padding: '9px 8px', fontSize: '12px', color: '#cbd5e1' }}>{(p.companies || []).join(', ')}</td>
                <td style={{ padding: '9px 8px', color: p.video_status === 'GENERATED' ? '#4ade80' : '#94a3b8', fontWeight: 600 }}>
                  {p.video_status}
                </td>
                <td style={{ padding: '9px 8px' }}>
                  <button
                    className="btn btn-secondary"
                    style={{ padding: '4px 10px', fontSize: '12px', borderColor: p.approved_for_publish ? '#22c55e' : '#475569' }}
                    onClick={() => handleApprove(p.problem_index, p.approved_for_publish)}
                    disabled={busy === `app_${p.problem_index}`}
                  >
                    {p.approved_for_publish ? '✓ Approved' : 'Approve'}
                  </button>
                </td>
                <td style={{ padding: '9px 8px', display: 'flex', gap: '6px' }}>
                  <button className="btn btn-primary" style={{ padding: '5px 10px', fontSize: '12px' }} onClick={() => openDetail(p.problem_index)}>
                    Preview
                  </button>
                  <button className="btn btn-secondary" style={{ padding: '5px 10px', fontSize: '12px' }} onClick={() => handleRender(p.problem_index)} disabled={busy === `ren_${p.problem_index}`}>
                    Render
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {selected && (
        <div
          style={{ position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.75)', zIndex: 1000, display: 'flex', justifyContent: 'center', alignItems: 'center', padding: '20px' }}
          onClick={() => setSelected(null)}
        >
          <div className="card" style={{ maxWidth: '980px', width: '100%', maxHeight: '90vh', overflowY: 'auto', border: '1px solid #38bdf8' }} onClick={(e) => e.stopPropagation()}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '12px' }}>
              <h3 style={{ margin: 0 }}>LC #{selected.package.leetcode_number}: {selected.package.title}</h3>
              <button className="btn btn-secondary" onClick={() => setSelected(null)}>Close</button>
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: '300px 1fr', gap: '16px' }}>
              <div>
                {selected.state.video_status === 'GENERATED' ? (
                  <video controls src={`${API_BASE}/dsa/videos/${selected.state.problem_index}/stream`} style={{ width: '100%', borderRadius: '12px', background: '#000' }} />
                ) : (
                  <div style={{ padding: '40px 14px', textAlign: 'center', background: '#07142e', borderRadius: '12px', color: '#94a3b8' }}>Not rendered yet</div>
                )}
              </div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
                <div><strong>Intuition:</strong> {selected.package.intuition_summary}</div>
                <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
                  {selected.package.leetcode_url && (
                    <a href={selected.package.leetcode_url} target="_blank" rel="noreferrer" className="btn btn-secondary" style={{ fontSize: '12px', textDecoration: 'none' }}>
                      Open LeetCode #{selected.package.leetcode_number} ↗
                    </a>
                  )}
                  <a href={`${API_BASE}/dsa/pdf/${selected.package.problem_index}`} target="_blank" rel="noreferrer" className="btn btn-primary" style={{ fontSize: '12px', textDecoration: 'none' }}>
                    Open Problem PDF 📄
                  </a>
                </div>
                <pre style={{ background: '#0b1220', padding: '10px', borderRadius: '8px', fontSize: '12px', color: '#bae6fd' }}>{selected.package.python_code}</pre>
                <div>
                  <strong style={{ color: '#facc15' }}>MiniMax H3 Prompts ({selected.package.h3_prompts.length} shots):</strong>
                  <pre style={{ maxHeight: '180px', overflowY: 'auto', background: '#0b1220', padding: '10px', borderRadius: '8px', fontSize: '11.5px', color: '#86efac' }}>
                    {selected.package.h3_prompts.map((h: any) => `[Shot ${h.scene_number} • ${h.mode} • ${h.clip_duration_sec}s]\n${h.prompt_text}`).join('\n\n---\n\n')}
                  </pre>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

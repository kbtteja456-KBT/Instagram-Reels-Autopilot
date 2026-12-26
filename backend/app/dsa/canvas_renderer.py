"""True Continuous 30 FPS HTML5 Canvas Studio Motion-Graphics Renderer for Top-Company DSA Reels.

Uses headless Chromium HTML5 2D Canvas with Gaussian neon bloom, spring physics,
3D frosted-glass isometric bars, animated liquid sine-wave water, expressive AI coder
mascot, live two-pointer laser sweeps, and drop-in macOS Python editor animations.
"""

import base64
import json
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from playwright.sync_api import sync_playwright

from backend.app.core.ffmpeg_utils import get_ffmpeg_binary
from backend.app.dsa.models import DSABeatSpec, DSAProblemPackage

WIDTH = 1080
HEIGHT = 1920
FPS = 30

_CANVAS_HTML_TEMPLATE = r"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8" /></head>
<body style="margin:0;background:#040b1e;overflow:hidden;">
<canvas id="c" width="1080" height="1920"></canvas>
<script>
const W = 1080, H = 1920;
const ctx = document.getElementById('c').getContext('2d');
const SPEC = __SPEC_JSON__;

function clamp(v, lo=0, hi=1) { return Math.max(lo, Math.min(hi, v)); }
function lerp(a, b, t) { return a + (b - a) * t; }
function easeOutBack(x) {
  const c1 = 1.70158, c3 = c1 + 1;
  return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2);
}
function easeOutCubic(x) { return 1 - Math.pow(1 - x, 3); }
function easeInOut(x) { return x < 0.5 ? 4*x*x*x : 1 - Math.pow(-2*x+2, 3)/2; }

function roundRect(x, y, w, h, r) {
  ctx.beginPath();
  ctx.moveTo(x+r, y);
  ctx.arcTo(x+w, y, x+w, y+h, r);
  ctx.arcTo(x+w, y+h, x, y+h, r);
  ctx.arcTo(x, y+h, x, y, r);
  ctx.arcTo(x, y, x+w, y, r);
  ctx.closePath();
}

function drawPill(cx, y, text, borderCol, textCol, fillCol='rgba(8,18,46,0.85)', font='700 23px "Segoe UI", Arial', padX=26, h=46) {
  ctx.save();
  ctx.font = font;
  const tw = ctx.measureText(text).width;
  const pw = tw + padX * 2;
  const x = cx - pw / 2;
  ctx.shadowColor = borderCol;
  ctx.shadowBlur = 14;
  roundRect(x, y, pw, h, h/2);
  ctx.fillStyle = fillCol;
  ctx.fill();
  ctx.lineWidth = 2.5;
  ctx.strokeStyle = borderCol;
  ctx.stroke();
  ctx.shadowBlur = 0;
  ctx.fillStyle = textCol;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, cx, y + h/2 + 1);
  ctx.restore();
  return y + h;
}

function drawBackdrop(t, shakeX=0, shakeY=0) {
  ctx.save();
  ctx.translate(shakeX, shakeY);
  const grad = ctx.createRadialGradient(W*0.5, H*0.47, 60, W*0.5, H*0.47, 980);
  grad.addColorStop(0, '#13469b');
  grad.addColorStop(0.48, '#092258');
  grad.addColorStop(1, '#040b1e');
  ctx.fillStyle = grad;
  ctx.fillRect(-30, -30, W+60, H+60);

  // Faint floating code glyphs
  const glyphs = [
    [95, 290, '</>', 48], [910, 310, '{ }', 48],
    [82, 820, '[ ]', 48], [915, 760, 'O(N)', 34],
    [130, 1480, 'def', 38], [890, 1440, '=>', 42],
  ];
  ctx.fillStyle = 'rgba(147, 197, 253, 0.08)';
  for (let i = 0; i < glyphs.length; i++) {
    const [gx, gy, txt, sz] = glyphs[i];
    ctx.font = `700 ${sz}px Consolas, monospace`;
    ctx.fillText(txt, gx, gy + Math.sin(t*1.2 + i)*10);
  }

  // Twinkling drifting particles
  for (let i = 0; i < 36; i++) {
    const sx = (i * 197 + 43 + Math.sin(t*0.5 + i)*14) % W;
    const sy = ((i * 263 + t * (22 + (i % 4)*9))) % H;
    const r = (i % 3 === 0) ? 2.8 : 1.6;
    const a = 0.25 + 0.45 * (0.5 + 0.5*Math.sin(t*2.5 + i));
    ctx.fillStyle = `rgba(186, 230, 253, ${a.toFixed(2)})`;
    ctx.beginPath();
    ctx.arc(sx, sy, r, 0, Math.PI*2);
    ctx.fill();
  }
  ctx.restore();
}

function drawStageRing(cy, rx, ry, alpha=1) {
  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.shadowColor = '#22d3ee';
  ctx.shadowBlur = 24;
  ctx.strokeStyle = 'rgba(103, 232, 249, 0.55)';
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.ellipse(W/2, cy, rx, ry, 0, 0, Math.PI*2);
  ctx.stroke();

  ctx.shadowBlur = 0;
  ctx.strokeStyle = 'rgba(56, 189, 248, 0.22)';
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.ellipse(W/2, cy, rx*0.86, ry*0.78, 0, 0, Math.PI*2);
  ctx.stroke();
  ctx.restore();
}

function drawMascot(x, y, t, mood='neutral') {
  const bob = Math.sin(t * 2.8) * 7;
  ctx.save();
  ctx.translate(x, y + bob);

  // Glow halo
  const halo = ctx.createRadialGradient(0, 0, 10, 0, 0, 74);
  halo.addColorStop(0, mood==='wrong' ? 'rgba(239,68,68,0.28)' : 'rgba(56,189,248,0.28)');
  halo.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = halo;
  ctx.beginPath(); ctx.arc(0, 0, 74, 0, Math.PI*2); ctx.fill();

  // Antenna
  ctx.strokeStyle = '#facc15'; ctx.lineWidth = 4;
  ctx.beginPath(); ctx.moveTo(0, -44); ctx.lineTo(0, -60); ctx.stroke();
  ctx.fillStyle = mood==='idea' ? '#facc15' : '#38bdf8';
  ctx.shadowColor = ctx.fillStyle; ctx.shadowBlur = 14;
  ctx.beginPath(); ctx.arc(0, -64, 7, 0, Math.PI*2); ctx.fill();
  ctx.shadowBlur = 0;

  // Rounded 3D-shaded white/silver robot head
  const headGrad = ctx.createLinearGradient(-44, -44, 44, 44);
  headGrad.addColorStop(0, '#f8fafc');
  headGrad.addColorStop(1, '#94a3b8');
  roundRect(-44, -44, 88, 72, 24);
  ctx.fillStyle = headGrad; ctx.fill();
  ctx.strokeStyle = '#bae6fd'; ctx.lineWidth = 2.5; ctx.stroke();

  // Visor screen
  roundRect(-34, -30, 68, 42, 14);
  ctx.fillStyle = '#07132e'; ctx.fill();

  // Expressive eyes
  ctx.fillStyle = mood==='wrong' ? '#ef4444' : (mood==='happy' ? '#4ade80' : '#38bdf8');
  ctx.shadowColor = ctx.fillStyle; ctx.shadowBlur = 10;
  if (mood === 'wrong') {
    ctx.lineWidth = 4; ctx.strokeStyle = '#ef4444';
    ctx.beginPath(); ctx.moveTo(-20,-15); ctx.lineTo(-10,-5); ctx.moveTo(-10,-15); ctx.lineTo(-20,-5); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(10,-15); ctx.lineTo(20,-5); ctx.moveTo(20,-15); ctx.lineTo(10,-5); ctx.stroke();
  } else if (mood === 'happy' || mood === 'idea') {
    ctx.lineWidth = 4; ctx.strokeStyle = '#4ade80';
    ctx.beginPath(); ctx.arc(-15, -6, 7, Math.PI, 0); ctx.stroke();
    ctx.beginPath(); ctx.arc(15, -6, 7, Math.PI, 0); ctx.stroke();
  } else {
    roundRect(-21, -18, 12, 16, 6); ctx.fill();
    roundRect(9, -18, 12, 16, 6); ctx.fill();
  }
  ctx.shadowBlur = 0;

  // Mood badge beside mascot
  if (mood === 'curious' || mood === 'idea') {
    const tag = mood === 'curious' ? '?' : '!';
    ctx.fillStyle = '#facc15';
    ctx.beginPath(); ctx.arc(46, -42, 15, 0, Math.PI*2); ctx.fill();
    ctx.fillStyle = '#040b1e'; ctx.font = '800 20px Arial'; ctx.textAlign='center'; ctx.textBaseline='middle';
    ctx.fillText(tag, 46, -41);
  }
  ctx.restore();
}

function drawIsoBar(x, yBot, w, h, dx, dy, colors, active=false, dashedOnly=false) {
  if (![x, yBot, w, h, dx, dy].every(Number.isFinite)) {
    return { tx: 0, ty: 0 };
  }
  if (dashedOnly) {
    ctx.save();
    ctx.setLineDash([7, 6]);
    ctx.strokeStyle = 'rgba(244, 114, 182, 0.72)';
    ctx.lineWidth = 2.5;
    ctx.strokeRect(x, yBot - h, w, h);
    ctx.restore();
    return { tx: x + w/2 + dx/2, ty: yBot - h - dy/2 };
  }
  if (h <= 2) {
    ctx.save();
    ctx.fillStyle = 'rgba(30, 80, 175, 0.25)';
    ctx.strokeStyle = 'rgba(147, 197, 253, 0.45)';
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.moveTo(x, yBot); ctx.lineTo(x+w, yBot); ctx.lineTo(x+w+dx, yBot-dy); ctx.lineTo(x+dx, yBot-dy);
    ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.restore();
    return { tx: x + w/2 + dx/2, ty: yBot - dy/2 };
  }
  const yTop = yBot - h;
  ctx.save();
  if (active) {
    ctx.shadowColor = colors.glow || '#38bdf8';
    ctx.shadowBlur = 18;
  }
  // Right face
  ctx.fillStyle = colors.side;
  ctx.beginPath();
  ctx.moveTo(x+w, yTop); ctx.lineTo(x+w+dx, yTop-dy); ctx.lineTo(x+w+dx, yBot-dy); ctx.lineTo(x+w, yBot);
  ctx.closePath(); ctx.fill();

  // Front face gradient
  const fg = ctx.createLinearGradient(x, yTop, x, yBot);
  fg.addColorStop(0, colors.frontTop);
  fg.addColorStop(1, colors.frontBot);
  ctx.fillStyle = fg;
  ctx.fillRect(x, yTop, w, h);

  // Top face
  ctx.fillStyle = colors.top;
  ctx.beginPath();
  ctx.moveTo(x, yTop); ctx.lineTo(x+dx, yTop-dy); ctx.lineTo(x+w+dx, yTop-dy); ctx.lineTo(x+w, yTop);
  ctx.closePath(); ctx.fill();

  // Crisp glowing wireframe edges
  ctx.strokeStyle = colors.edge;
  ctx.lineWidth = active ? 2.4 : 1.6;
  ctx.strokeRect(x, yTop, w, h);
  ctx.beginPath();
  ctx.moveTo(x, yTop); ctx.lineTo(x+dx, yTop-dy); ctx.lineTo(x+w+dx, yTop-dy); ctx.lineTo(x+w+dx, yBot-dy); ctx.lineTo(x+w, yBot);
  ctx.moveTo(x+w, yTop); ctx.lineTo(x+w+dx, yTop-dy);
  ctx.stroke();
  ctx.restore();
  return { tx: x + w/2 + dx/2, ty: yTop - dy/2 };
}

function drawWaterPrism(x, yBot, w, h, dx, dy, t, phaseOffset=0) {
  if (h <= 2) return { tx: x + w/2 + dx/2, ty: yBot - dy/2 };
  const yTop = yBot - h;
  const wave = Math.sin(t * 5.0 + phaseOffset) * 3.5;
  ctx.save();
  ctx.shadowColor = '#06b6d4';
  ctx.shadowBlur = 14;
  // Side liquid face
  ctx.fillStyle = 'rgba(8, 145, 178, 0.72)';
  ctx.beginPath();
  ctx.moveTo(x+w, yTop + wave); ctx.lineTo(x+w+dx, yTop-dy + wave); ctx.lineTo(x+w+dx, yBot-dy); ctx.lineTo(x+w, yBot);
  ctx.closePath(); ctx.fill();
  // Front liquid face
  const wg = ctx.createLinearGradient(x, yTop, x, yBot);
  wg.addColorStop(0, 'rgba(34, 211, 238, 0.78)');
  wg.addColorStop(1, 'rgba(6, 182, 212, 0.56)');
  ctx.fillStyle = wg;
  ctx.fillRect(x, yTop + wave, w, h - wave);
  // Shimmering water surface diamond
  ctx.fillStyle = 'rgba(165, 243, 252, 0.85)';
  ctx.beginPath();
  ctx.moveTo(x, yTop+wave); ctx.lineTo(x+dx, yTop-dy+wave); ctx.lineTo(x+w+dx, yTop-dy+wave); ctx.lineTo(x+w, yTop+wave);
  ctx.closePath(); ctx.fill();
  ctx.strokeStyle = 'rgba(207, 250, 254, 0.9)'; ctx.lineWidth = 1.6; ctx.stroke();
  ctx.restore();
  return { tx: x + w/2 + dx/2, ty: yTop - dy/2 + wave };
}

function drawGoldCoin(cx, cy, label, scale=1, isPink=false) {
  if (scale <= 0.05) return;
  ctx.save();
  ctx.translate(cx, cy);
  ctx.scale(scale, scale);
  ctx.shadowColor = isPink ? '#f472b6' : '#facc15';
  ctx.shadowBlur = 18;
  const rg = ctx.createRadialGradient(-6, -6, 3, 0, 0, 24);
  if (isPink) {
    rg.addColorStop(0, '#f9a8d4'); rg.addColorStop(1, '#db2777');
  } else {
    rg.addColorStop(0, '#fef08a'); rg.addColorStop(1, '#d97706');
  }
  ctx.fillStyle = rg;
  ctx.beginPath(); ctx.arc(0, 0, 23, 0, Math.PI*2); ctx.fill();
  ctx.lineWidth = 2.8; ctx.strokeStyle = isPink ? '#ffffff' : '#fef9c3'; ctx.stroke();
  ctx.shadowBlur = 0;
  ctx.fillStyle = isPink ? '#ffffff' : '#0f172a';
  ctx.font = '800 20px "Segoe UI", Arial';
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.fillText(label, 0, 1);
  ctx.restore();
}

function tokenizePy(line) {
  const kws = new Set(['def','return','import','from','if','else','elif','for','while','in','and','or','not','True','False','None']);
  const bis = new Set(['len','max','min','range','enumerate','print','heapq']);
  const re = /(".*?"|'.*?'|#.*|\b\d+(?:\.\d+)?\b|\b[a-zA-Z_]\w*\b|[^\s\w]|\s+)/g;
  const out = [];
  let m;
  while ((m = re.exec(line)) !== null) {
    const tok = m[0];
    let col = '#f8fafc';
    if (tok.startsWith('#')) col = '#64748b';
    else if (tok.startsWith('"') || tok.startsWith("'")) col = '#4ade80';
    else if (/^\d+(\.\d+)?$/.test(tok)) col = '#facc15';
    else if (kws.has(tok)) col = '#f472b6';
    else if (bis.has(tok)) col = '#38bdf8';
    out.push([tok, col]);
  }
  return out;
}

function drawCodeEditor(x, y, w, h, filename, lines, activeLines, prog, compText, alpha=1, expectedOutText='') {
  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.shadowColor = 'rgba(245, 158, 11, 0.35)';
  ctx.shadowBlur = 28;
  roundRect(x, y, w, h, 24);
  ctx.fillStyle = 'rgba(11, 17, 32, 0.94)';
  ctx.fill();
  ctx.lineWidth = 2.5;
  ctx.strokeStyle = '#f59e0b';
  ctx.stroke();
  ctx.shadowBlur = 0;

  // Title bar
  roundRect(x, y, w, 48, 24);
  ctx.fillStyle = 'rgba(23, 33, 56, 0.98)';
  ctx.fill();
  ctx.fillRect(x, y+26, w, 22);
  const dots = [[x+28, '#ef4444'], [x+56, '#facc15'], [x+84, '#22c55e']];
  for (const [dx, dc] of dots) {
    ctx.fillStyle = dc; ctx.beginPath(); ctx.arc(dx, y+24, 7.5, 0, Math.PI*2); ctx.fill();
  }
  ctx.fillStyle = '#94a3b8'; ctx.font = '600 20px Consolas, monospace'; ctx.textAlign='right';
  ctx.fillText(filename, x + w - 26, y + 31);

  ctx.textAlign = 'left'; ctx.textBaseline = 'top';
  ctx.font = '600 22px Consolas, monospace';
  const totalLines = lines.length;
  const typedExact = clamp(prog / 0.62) * totalLines;
  const fullLines = Math.floor(typedExact);
  const hlPool = (activeLines && activeLines.length) ? activeLines : lines.map((_, idx) => idx + 1);
  const activeStepIdx = hlPool[Math.min(hlPool.length - 1, Math.floor(clamp((prog - 0.15) / 0.78) * hlPool.length))];
  let ly = y + 62;

  for (let i = 0; i < totalLines; i++) {
    if (i > fullLines) break;
    const isHighlighted = (prog < 0.62) ? (i === Math.min(fullLines, totalLines - 1)) : ((i + 1) === activeStepIdx);
    if (isHighlighted) {
      ctx.fillStyle = 'rgba(56, 189, 248, 0.18)';
      ctx.fillRect(x + 12, ly - 4, w - 24, 32);
    }
    const lineStr = lines[i];
    const visLen = (i < fullLines) ? lineStr.length : Math.floor((typedExact - fullLines) * lineStr.length);
    const subStr = lineStr.slice(0, visLen);

    let tx = x + 30;
    for (const [tok, col] of tokenizePy(subStr)) {
      ctx.fillStyle = col;
      ctx.fillText(tok, tx, ly);
      tx += ctx.measureText(tok).width;
    }
    if (i === Math.min(fullLines, totalLines - 1)) {
      ctx.fillStyle = '#facc15';
      ctx.fillRect(tx + 3, ly + 2, 11, 22);
    }
    ly += 33;
  }

  if (prog > 0.45) {
    const pop = easeOutBack(clamp((prog - 0.45)/0.3));
    ctx.save();
    ctx.translate(W/2, y + h - 32);
    ctx.scale(pop, pop);
    const outLbl = expectedOutText ? `Output: ${expectedOutText}  |  ` : '';
    drawPill(0, -23, `${outLbl}${compText}`, '#34d399', '#34d399', 'rgba(6, 40, 32, 0.92)', '700 21px "Segoe UI", Arial');
    ctx.restore();
  }
  ctx.restore();
}

// Compute Trapping Rain Water step schedule for Beat 4 smooth two-pointer animation
function getTrapSteps(heights) {
  let l = 0, r = heights.length - 1, lm = 0, rm = 0, total = 0;
  const steps = [];
  const waterArr = new Array(heights.length).fill(0);
  while (l < r) {
    if (heights[l] < heights[r]) {
      lm = Math.max(lm, heights[l]);
      const add = Math.max(0, lm - heights[l]);
      waterArr[l] = add;
      total += add;
      steps.push({ l, r, focus: l, side: 'L', add, total, waterSnapshot: waterArr.slice() });
      l++;
    } else {
      rm = Math.max(rm, heights[r]);
      const add = Math.max(0, rm - heights[r]);
      waterArr[r] = add;
      total += add;
      steps.push({ l, r, focus: r, side: 'R', add, total, waterSnapshot: waterArr.slice() });
      r--;
    }
  }
  return steps;
}
const TRAP_STEPS = SPEC.problem_index === 1 ? getTrapSteps([0,1,0,2,1,0,1,3,2,1,2,1]) : [];

window.renderAtTime = (t) => {
  // Locate active beat
  let bIdx = SPEC.beats.length - 1;
  for (let i = 0; i < SPEC.beats.length; i++) {
    if (t >= SPEC.beats[i].t0 && t < SPEC.beats[i].t1) { bIdx = i; break; }
  }
  const b = SPEC.beats[bIdx];
  const dur = Math.max(0.1, b.t1 - b.t0);
  const p = clamp((t - b.t0) / dur);

  // Micro shake when wrong guesses get X-crossed
  let shakeX = 0, shakeY = 0;
  if (b.beat_type === 'wrong_guess' && p > 0.36 && p < 0.50) {
    shakeX = Math.sin(t * 90) * 9;
    shakeY = Math.cos(t * 75) * 6;
  }

  drawBackdrop(t, shakeX, shakeY);
  ctx.save();
  ctx.translate(shakeX, shakeY);

  // Header brand pills
  const yAfterSeries = drawPill(W/2, 102, SPEC.series_badge, '#cbd5e1', '#f8fafc');
  if (b.title_top) {
    drawPill(W/2, yAfterSeries + 12, b.title_top, '#f59e0b', '#facc15');
  }

  // Headline
  if (b.title_highlight) {
    const ty = b.show_code_card ? 220 : 230;
    ctx.save();
    const fs = b.title_highlight.length <= 20 ? 52 : 41;
    ctx.font = `800 ${fs}px "Segoe UI", Arial`;
    ctx.textAlign = 'center';
    const col = b.beat_type === 'wrong_guess' ? '#ef4444' : '#facc15';
    ctx.shadowColor = col; ctx.shadowBlur = 18;
    ctx.fillStyle = col;
    ctx.fillText(b.title_highlight, W/2, ty + 38);
    ctx.restore();
  }

  // Mascot mood per beat
  const moodMap = { hook: 'curious', wrong_guess: (p > 0.36 ? 'wrong' : 'curious'), intuition: 'idea', step_build: 'happy', code_drop: 'idea', challenge: 'curious' };
  const mascotY = b.show_code_card ? 170 : 178;
  drawMascot(945, mascotY, t, moodMap[b.beat_type] || 'neutral');

  // Wrong-guess pills & red X slashes
  if (b.wrong_badges && b.wrong_badges.length) {
    const xs = [W/2 - 140, W/2 + 140];
    for (let i = 0; i < Math.min(2, b.wrong_badges.length); i++) {
      drawPill(xs[i], 325, b.wrong_badges[i], '#e2e8f0', '#ffffff', 'rgba(8,18,46,0.9)', '800 32px Arial', 32, 54);
      if (p > 0.36) {
        const xp = easeOutCubic(clamp((p - 0.36) / 0.14));
        ctx.save();
        ctx.strokeStyle = '#ef4444'; ctx.lineWidth = 10; ctx.lineCap = 'round';
        ctx.shadowColor = '#ef4444'; ctx.shadowBlur = 16;
        ctx.beginPath();
        ctx.moveTo(xs[i]-85, 322); ctx.lineTo(xs[i]-85 + 170*xp, 322 + 60*xp);
        ctx.moveTo(xs[i]+85, 322); ctx.lineTo(xs[i]+85 - 170*xp, 322 + 60*xp);
        ctx.stroke();
        ctx.restore();
      }
    }
    // Countdown radial ring before buzzer
    if (p < 0.38) {
      const rem = 3 - Math.floor((p / 0.38) * 3);
      ctx.save();
      ctx.strokeStyle = '#facc15'; ctx.lineWidth = 6;
      ctx.beginPath();
      ctx.arc(W/2, 465, 42, -Math.PI/2, -Math.PI/2 + Math.PI*2*(1 - p/0.38));
      ctx.stroke();
      ctx.fillStyle = '#ffffff'; ctx.font = '800 36px Arial'; ctx.textAlign='center'; ctx.textBaseline='middle';
      ctx.fillText(String(Math.max(1, rem)), W/2, 467);
      ctx.restore();
    }
  }

  // Secondary pills / equations
  if (b.pill_badges && b.pill_badges.length && !b.show_code_card) {
    const gap = 290;
    const sx = W/2 - ((b.pill_badges.length - 1)*gap)/2;
    for (let i = 0; i < Math.min(2, b.pill_badges.length); i++) {
      drawPill(sx + i*gap, 310, b.pill_badges[i], i===0 ? '#22d3ee' : '#f59e0b', '#ffffff');
    }
  }
  if (b.equation_badges && b.equation_badges.length && !b.show_code_card && b.beat_type !== 'step_build') {
    drawPill(W/2, 315, b.equation_badges.join('  •  '), '#22d3ee', '#ffffff', 'rgba(8,22,58,0.9)', '700 28px "Segoe UI", Arial', 28, 50);
  }

  // Dynamic Stage geometry (smoothly shrinks/slides down during code_drop)
  const codeEase = b.show_code_card ? easeInOut(clamp(p / 0.22)) : 0;
  const stageYBot = 1240 + codeEase * 55;
  const maxBarPx = 500 - codeEase * 235;

  // Stage Floor Ring
  drawStageRing(stageYBot + 15, 455, 76);

  // Code window slides down cleanly during code_drop
  if (b.show_code_card && b.code_lines.length) {
    const slideY = 305 - (1 - codeEase) * 140;
    drawCodeEditor(72, slideY, W - 144, 535, b.code_filename, b.code_lines, b.active_code_lines, p, `${SPEC.time_complexity} Time  •  ${SPEC.space_complexity} Space`, codeEase, b.expected_output || SPEC.expected_output || '');
    if (p > 0.35) {
      drawPill(W/2, 1345, "SAVE THIS REEL FOR INTERVIEW REVISION", '#34d399', '#6ee7b7', 'rgba(6, 40, 32, 0.92)', '800 23px "Segoe UI", Arial', 26, 46);
    }
  }

  const mode = b.visual_mode || 'water_bars';
  const vals = b.array_values.length ? b.array_values : [0,1,0,2,1,0,1,3,2,1,2,1];
  const vlabels = b.visual_labels || [];
  const activeSet = new Set(b.active_indices || []);

  if (mode === 'water_bars') {
    const nBars = vals.length;
    let curWater = new Array(nBars).fill(0);
    let act = new Set(b.active_indices || []);
    let stepCur = null;

    if (b.beat_type === 'hook') {
      for (let d = 0; d < 18; d++) {
        const rx = 160 + (d * 47) % 760;
        const ry = 460 + ((t * 420 + d * 170) % 720);
        ctx.strokeStyle = 'rgba(103, 232, 249, 0.55)'; ctx.lineWidth = 2.5;
        ctx.beginPath(); ctx.moveTo(rx, ry); ctx.lineTo(rx, ry + 22); ctx.stroke();
      }
    } else if (b.beat_type === 'intuition') {
      const fillP = easeOutCubic(clamp((p - 0.32) / 0.45));
      curWater[5] = 2 * fillP;
    } else if (b.beat_type === 'step_build' && TRAP_STEPS.length > 0) {
      const exactStep = clamp(p * 1.05) * (TRAP_STEPS.length - 1);
      const si = Math.min(TRAP_STEPS.length - 1, Math.floor(exactStep));
      stepCur = TRAP_STEPS[si];
      curWater = stepCur.waterSnapshot.slice();
      act = new Set([stepCur.l, stepCur.r, stepCur.focus]);
      drawPill(W/2, 315, `WATER STORED:  ${stepCur.total} / 6 UNITS`, '#facc15', '#facc15', 'rgba(10, 26, 62, 0.92)', '800 28px "Segoe UI", Arial', 30, 52);
    } else if (b.beat_type === 'code_drop') {
      curWater = b.water_levels.slice();
    }

    const maxH = Math.max(1, ...vals.map((v, idx) => v + (curWater[idx] || 0) + (b.beat_type === 'challenge' ? 2 : 0)));
    const unitPx = maxBarPx / maxH;
    const availW = 820;
    const stepW = Math.floor(availW / nBars);
    const barW = Math.max(30, Math.floor(stepW * 0.76));
    const dx = Math.max(10, Math.floor(barW * 0.32));
    const dy = Math.max(8, Math.floor(barW * 0.22));
    const xStart = Math.floor((W - nBars * stepW) / 2 - dx / 2);

    const tops = [];
    const wTops = [];
    for (let i = 0; i < nBars; i++) {
      const rise = (b.beat_type === 'hook' || b.beat_type === 'challenge')
        ? easeOutBack(clamp((p * dur - i * 0.04) / 0.55))
        : 1;
      const bx = xStart + i * stepW;
      const bh = Math.max(0, vals[i] * unitPx * rise);
      const isAct = act.has(i);
      const barCols = {
        frontTop: isAct ? 'rgba(56, 189, 248, 0.85)' : 'rgba(30, 86, 192, 0.74)',
        frontBot: isAct ? 'rgba(14, 116, 144, 0.9)' : 'rgba(12, 34, 90, 0.88)',
        top: isAct ? 'rgba(125, 211, 252, 0.9)' : 'rgba(96, 165, 250, 0.76)',
        side: isAct ? 'rgba(8, 145, 178, 0.85)' : 'rgba(15, 45, 118, 0.86)',
        edge: isAct ? 'rgba(165, 243, 252, 1)' : 'rgba(147, 197, 253, 0.78)',
        glow: '#38bdf8',
      };
      const bt = drawIsoBar(bx, stageYBot, barW, bh, dx, dy, barCols, isAct);
      tops.push(bt);

      if (b.beat_type === 'challenge' && (b.water_levels[i] || 0) > 0) {
        const wh = b.water_levels[i] * unitPx * rise;
        const dt = drawIsoBar(bx, stageYBot - bh, barW, wh, dx, dy, barCols, false, true);
        wTops.push(dt);
      } else if ((curWater[i] || 0) > 0.05) {
        const wt = drawWaterPrism(bx, stageYBot - bh, barW, curWater[i] * unitPx, dx, dy, t, i * 0.7);
        wTops.push(wt);
      } else {
        wTops.push(bt);
      }
    }

    if (b.beat_type === 'intuition' && tops.length >= 8) {
      const beamP = easeOutCubic(clamp(p / 0.45));
      const leftTop = tops[3], rightTop = tops[7], target = tops[5];
      ctx.save();
      ctx.lineWidth = 4; ctx.setLineDash([10, 7]);
      ctx.strokeStyle = '#34d399'; ctx.shadowColor = '#34d399'; ctx.shadowBlur = 12;
      ctx.beginPath(); ctx.moveTo(leftTop.tx, leftTop.ty); ctx.lineTo(leftTop.tx + (rightTop.tx - leftTop.tx)*beamP, leftTop.ty); ctx.stroke();
      ctx.strokeStyle = '#f59e0b'; ctx.shadowColor = '#f59e0b';
      ctx.beginPath(); ctx.moveTo(rightTop.tx, rightTop.ty); ctx.lineTo(rightTop.tx - (rightTop.tx - target.tx)*beamP, rightTop.ty); ctx.stroke();
      ctx.restore();
      drawPill(leftTop.tx - 20, leftTop.ty - 62, 'L_max = 2', '#34d399', '#34d399');
      drawPill(rightTop.tx + 10, rightTop.ty - 62, 'R_max = 3', '#f59e0b', '#f59e0b');
    }

    if (b.beat_type === 'step_build' && stepCur) {
      const lp = tops[stepCur.l], rp = tops[stepCur.r];
      drawPill(lp.tx, Math.min(lp.ty - 62, stageYBot - 220), `L=${stepCur.l}`, '#22d3ee', '#22d3ee', 'rgba(6,28,60,0.95)', '800 20px Arial', 16, 38);
      drawPill(rp.tx, Math.min(rp.ty - 62, stageYBot - 220), `R=${stepCur.r}`, '#f59e0b', '#f59e0b', 'rgba(40,22,8,0.95)', '800 20px Arial', 16, 38);
      for (const [kStr, lbl] of Object.entries(b.coin_badges || {})) {
        const k = parseInt(kStr, 10);
        if (curWater[k] > 0.1 && wTops[k]) {
          drawGoldCoin(wTops[k].tx, wTops[k].ty - 32, lbl, 1, false);
        }
      }
    }
    if (b.beat_type === 'challenge') {
      const cScale = easeOutBack(clamp((p - 0.2)/0.3));
      for (const [kStr, lbl] of Object.entries(b.coin_badges || {})) {
        const k = parseInt(kStr, 10);
        if (wTops[k]) drawGoldCoin(wTops[k].tx, wTops[k].ty - 32 + Math.sin(t*3 + k)*6, lbl, cScale, true);
      }
    }
  } else if (mode === 'container_walls') {
    const nBars = vals.length;
    const maxH = Math.max(1, ...vals);
    const unitPx = maxBarPx / maxH;
    const stepW = Math.floor(820 / nBars);
    const barW = Math.max(30, Math.floor(stepW * 0.65));
    const dx = 16, dy = 10;
    const xStart = Math.floor((W - nBars * stepW) / 2 - dx / 2);

    let lIdx = b.active_indices[0] ?? 0;
    let rIdx = b.active_indices[1] ?? (nBars - 1);
    if (b.beat_type === 'intuition') {
      lIdx = 0; rIdx = nBars - 1;
    } else if (b.beat_type === 'step_build') {
      lIdx = p < 0.35 ? 0 : (b.active_indices[0] ?? 1);
      rIdx = b.active_indices[1] ?? (nBars - 1);
    }
    const wallH = Math.min(vals[lIdx] || 1, vals[rIdx] || 1);
    const waterH = wallH * unitPx;
    const xL = xStart + lIdx * stepW + barW * 0.5;
    const xR = xStart + rIdx * stepW + barW * 0.5;
    const curArea = wallH * Math.max(0, rIdx - lIdx);

    if (b.beat_type === 'step_build') {
      drawPill(W/2, 315, `WIDTH ${rIdx - lIdx} × HEIGHT ${wallH} = AREA ${curArea}`, '#facc15', '#facc15', 'rgba(10, 26, 62, 0.92)', '800 26px "Segoe UI", Arial', 28, 50);
    }
    if (b.beat_type !== 'hook' && b.beat_type !== 'wrong_guess' && b.beat_type !== 'challenge') {
      const wFill = easeOutCubic(clamp(p / 0.4));
      const drawWH = waterH * wFill;
      const wg = ctx.createLinearGradient(0, stageYBot - drawWH, 0, stageYBot);
      wg.addColorStop(0, 'rgba(34, 211, 238, 0.58)');
      wg.addColorStop(1, 'rgba(6, 182, 212, 0.25)');
      ctx.fillStyle = wg;
      ctx.fillRect(xL, stageYBot - drawWH, Math.max(20, xR - xL), drawWH);
      ctx.strokeStyle = '#67e8f9'; ctx.lineWidth = 3;
      ctx.strokeRect(xL, stageYBot - drawWH, Math.max(20, xR - xL), drawWH);
    }
    for (let i = 0; i < nBars; i++) {
      const rise = (b.beat_type === 'hook' || b.beat_type === 'challenge')
        ? easeOutBack(clamp((p * dur - i * 0.04) / 0.5))
        : 1;
      const isEnd = (i === lIdx || i === rIdx) && b.beat_type !== 'hook';
      const bh = vals[i] * unitPx * rise;
      drawIsoBar(xStart + i * stepW, stageYBot, barW, bh, dx, dy, {
        frontTop: isEnd ? '#f59e0b' : 'rgba(30, 86, 192, 0.78)',
        frontBot: isEnd ? '#b45309' : 'rgba(12, 34, 90, 0.9)',
        top: isEnd ? '#fde047' : 'rgba(96, 165, 250, 0.8)',
        side: isEnd ? '#d97706' : 'rgba(15, 45, 118, 0.88)',
        edge: isEnd ? '#fef08a' : '#93c5fd',
        glow: '#f59e0b',
      }, isEnd);
      ctx.fillStyle = isEnd ? '#fde047' : '#cbd5e1';
      ctx.font = '800 22px Arial'; ctx.textAlign = 'center';
      ctx.fillText(String(vals[i]), xStart + i * stepW + barW / 2, stageYBot - bh - 16);
    }
    if (b.beat_type === 'step_build' || b.beat_type === 'intuition') {
      drawPill(xL, stageYBot - vals[lIdx]*unitPx - 68, `L=${lIdx}`, '#22d3ee', '#22d3ee');
      drawPill(xR, stageYBot - vals[rIdx]*unitPx - 68, `R=${rIdx}`, '#f59e0b', '#f59e0b');
    }
  } else if (mode === 'stock_chart') {
    // 70% Visual / 30% Voice animated Stock Buy/Sell chart with live Min & Profit HUD
    const chartLeft = 120, chartRight = 960, chartTop = stageYBot - maxBarPx + 70, chartBot = stageYBot - 75;
    const minV = Math.min(...vals), maxV = Math.max(...vals);
    const pts = vals.map((v, i) => ({
      x: chartLeft + (i / Math.max(1, vals.length - 1)) * (chartRight - chartLeft),
      y: chartBot - ((v - minV) / Math.max(1, maxV - minV)) * (chartBot - chartTop),
      v,
    }));
    let liveMin = vals[0], liveMinI = 0, liveBest = 0, liveBuyI = 0, liveSellI = 0;
    const scanIdx = b.beat_type === 'step_build'
      ? Math.min(pts.length - 1, Math.floor(clamp(p) * pts.length))
      : pts.length - 1;
    for (let i = 0; i <= scanIdx; i++) {
      if (vals[i] < liveMin) { liveMin = vals[i]; liveMinI = i; }
      if (vals[i] - liveMin > liveBest) { liveBest = vals[i] - liveMin; liveBuyI = liveMinI; liveSellI = i; }
    }
    const visCount = b.beat_type === 'hook' ? Math.max(2, Math.floor(easeOutCubic(p) * pts.length)) : (b.beat_type === 'step_build' ? scanIdx + 1 : pts.length);

    // Subtle horizontal gridlines
    ctx.save();
    ctx.strokeStyle = 'rgba(148,163,184,0.16)'; ctx.lineWidth = 1.5;
    for (let g = 0; g <= 3; g++) {
      const gy = chartTop + (g / 3) * (chartBot - chartTop);
      ctx.beginPath(); ctx.moveTo(chartLeft, gy); ctx.lineTo(chartRight, gy); ctx.stroke();
    }
    // Area fill under curve
    const areaG = ctx.createLinearGradient(0, chartTop, 0, chartBot);
    areaG.addColorStop(0, 'rgba(34, 211, 238, 0.28)'); areaG.addColorStop(1, 'rgba(34, 211, 238, 0.0)');
    ctx.beginPath();
    pts.slice(0, visCount).forEach((pt, idx) => idx === 0 ? ctx.moveTo(pt.x, pt.y) : ctx.lineTo(pt.x, pt.y));
    const lastVis = pts[visCount - 1];
    ctx.lineTo(lastVis.x, chartBot); ctx.lineTo(pts[0].x, chartBot); ctx.closePath();
    ctx.fillStyle = areaG; ctx.fill();

    // Glowing line
    ctx.strokeStyle = '#22d3ee'; ctx.lineWidth = 6; ctx.shadowColor = '#22d3ee'; ctx.shadowBlur = 16;
    ctx.beginPath();
    pts.slice(0, visCount).forEach((pt, idx) => idx === 0 ? ctx.moveTo(pt.x, pt.y) : ctx.lineTo(pt.x, pt.y));
    ctx.stroke();
    ctx.restore();

    // Profit vertical arrow between Buy and Sell
    if (liveBest > 0 && liveSellI < visCount && (b.beat_type === 'step_build' || b.beat_type === 'code_drop' || b.beat_type === 'intuition')) {
      const pB = pts[liveBuyI], pS = pts[liveSellI];
      ctx.save(); ctx.strokeStyle = '#facc15'; ctx.lineWidth = 4; ctx.setLineDash([8, 6]);
      ctx.beginPath(); ctx.moveTo(pB.x, pB.y); ctx.lineTo(pS.x, pB.y); ctx.lineTo(pS.x, pS.y); ctx.stroke();
      ctx.setLineDash([]); ctx.restore();
      drawPill((pB.x + pS.x) / 2, pB.y + 34, `+$${liveBest} PROFIT`, '#facc15', '#facc15', 'rgba(7,24,18,0.94)', '900 22px "Consolas", monospace', 18, 38);
    }

    pts.slice(0, visCount).forEach((pt, idx) => {
      const isBuy = idx === liveBuyI, isSell = idx === liveSellI && liveBest > 0;
      const isCur = b.beat_type === 'step_build' && idx === scanIdx;
      const rad = isCur ? 19 : (isBuy || isSell ? 16 : 11);
      ctx.fillStyle = isBuy ? '#34d399' : (isSell ? '#facc15' : '#0b1838');
      ctx.strokeStyle = isBuy ? '#34d399' : (isSell ? '#facc15' : '#38bdf8');
      ctx.lineWidth = 4;
      ctx.beginPath(); ctx.arc(pt.x, pt.y, rad, 0, Math.PI*2); ctx.fill(); ctx.stroke();
      ctx.fillStyle = '#f8fafc'; ctx.font = '800 24px "Consolas", monospace'; ctx.textAlign = 'center';
      ctx.fillText(String(pt.v), pt.x, pt.y - 26);
      ctx.fillStyle = '#94a3b8'; ctx.font = '700 17px Arial';
      ctx.fillText(`D${idx + 1}`, pt.x, chartBot + 30);
    });

    // Live HUD cards above chart (skip when code card occupies top)
    if (!b.show_code_card) {
      drawPill(295, 420, `MIN BUY: ${liveMin}`, '#34d399', '#34d399', 'rgba(6,40,32,0.94)', '900 28px "Consolas", monospace', 28, 54);
      drawPill(785, 420, `MAX PROFIT: ${liveBest}`, '#facc15', '#facc15', 'rgba(54,40,8,0.94)', '900 28px "Consolas", monospace', 28, 54);
    }
  } else if (mode === 'kadane_subarray') {
    // Full-animation 70% visual / 30% voice Kadane walkthrough (works dynamically for any array)
    const kSteps = [];
    let kCurr = vals[0], kBest = vals[0], kS = 0, kBS = 0, kBE = 0;
    kSteps.push({ i: 0, x: vals[0], prev: 0, curr: kCurr, best: kBest, reset: true, s: 0, e: 0, bs: 0, be: 0 });
    for (let i = 1; i < vals.length; i++) {
      const prev = kCurr;
      const reset = vals[i] > kCurr + vals[i];
      if (reset) { kCurr = vals[i]; kS = i; } else { kCurr = kCurr + vals[i]; }
      if (kCurr > kBest) { kBest = kCurr; kBS = kS; kBE = i; }
      kSteps.push({ i, x: vals[i], prev, curr: kCurr, best: kBest, reset, s: kS, e: i, bs: kBS, be: kBE });
    }
    const lastStep = kSteps[kSteps.length - 1];
    const stepF = clamp(p * kSteps.length, 0, kSteps.length - 0.001);
    const sIdx = b.beat_type === 'step_build' ? Math.floor(stepF) : (b.beat_type === 'code_drop' ? kSteps.length - 1 : -1);
    const curStep = sIdx >= 0 ? kSteps[sIdx] : lastStep;

    const kGap = Math.min(138, Math.floor(880 / vals.length));
    const kBw = Math.max(76, kGap - 12);
    const kBh = b.show_code_card ? 92 : 118;
    const kRowY = b.show_code_card ? 995 : (b.beat_type === 'step_build' ? 790 : 750);
    const kStartX = W / 2 - ((vals.length - 1) * kGap) / 2;

    const drawKBox = (cx, cy, val, st, sc = 1, badge = null, alpha = 1) => {
      ctx.save(); ctx.globalAlpha = alpha; ctx.translate(cx, cy); ctx.scale(sc, sc);
      let bg = '#0f2922', br = 'rgba(110,231,183,0.4)', fg = '#ecfdf5', gl = 'rgba(0,0,0,0)';
      if (st === 'neg') { bg = '#3a1219'; br = '#fb7185'; fg = '#ffe4e6'; gl = 'rgba(244,63,94,0.35)'; }
      else if (st === 'active') { bg = '#134e3a'; br = '#34d399'; fg = '#ffffff'; gl = 'rgba(52,211,153,0.55)'; }
      else if (st === 'gold') { bg = '#42330a'; br = '#facc15'; fg = '#fef9c3'; gl = 'rgba(250,204,21,0.58)'; }
      else if (st === 'dim') { bg = '#0a1815'; br = 'rgba(255,255,255,0.12)'; fg = '#64748b'; }
      ctx.shadowColor = gl; ctx.shadowBlur = (st === 'active' || st === 'gold') ? 24 : 10;
      roundRect(-kBw / 2, -kBh / 2, kBw, kBh, 16);
      ctx.fillStyle = bg; ctx.fill(); ctx.lineWidth = (st === 'gold' || st === 'active') ? 4 : 2.5; ctx.strokeStyle = br; ctx.stroke();
      ctx.shadowBlur = 0;
      ctx.fillStyle = fg; ctx.font = `900 ${Math.round(kBw * 0.4)}px "Consolas", monospace`;
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText(val > 0 ? `+${val}` : `${val}`, 0, 2);
      if (badge) {
        drawPill(0, -kBh / 2 - 26, badge, br, br, 'rgba(7,20,16,0.95)', '800 17px "Segoe UI", Arial', 12, 26);
      }
      ctx.restore();
    };

    const drawKBracket = (i1, i2, y, label, col = '#facc15') => {
      const x1 = kStartX + i1 * kGap - kBw / 2;
      const x2 = kStartX + i2 * kGap + kBw / 2;
      ctx.save(); ctx.strokeStyle = col; ctx.lineWidth = 5; ctx.lineCap = 'round';
      ctx.shadowColor = col; ctx.shadowBlur = 14;
      ctx.beginPath(); ctx.moveTo(x1, y - 14); ctx.lineTo(x1, y + 6); ctx.lineTo(x2, y + 6); ctx.lineTo(x2, y - 14); ctx.stroke();
      ctx.shadowBlur = 0;
      if (label) drawPill((x1 + x2) / 2, y + 48, label, col, col, 'rgba(7,24,18,0.95)', '900 24px "Segoe UI", Arial', 24, 44);
      ctx.restore();
    };

    // Animated HUD cards for step_build
    if (b.beat_type === 'step_build') {
      roundRect(80, 410, 430, 165, 24);
      ctx.fillStyle = curStep.curr < 0 ? 'rgba(69,10,20,0.92)' : 'rgba(7,35,28,0.92)'; ctx.fill();
      ctx.lineWidth = 3.5; ctx.strokeStyle = curStep.curr < 0 ? '#fb7185' : '#34d399'; ctx.stroke();
      ctx.fillStyle = '#94a3b8'; ctx.font = '800 20px "Segoe UI", Arial'; ctx.textAlign = 'center';
      ctx.fillText('RUNNING SUM (curr)', 295, 456);
      ctx.fillStyle = curStep.curr < 0 ? '#fda4af' : '#6ee7b7'; ctx.font = '900 60px "Consolas", monospace';
      ctx.fillText(curStep.curr > 0 ? `+${curStep.curr}` : `${curStep.curr}`, 295, 526);

      roundRect(570, 410, 430, 165, 24);
      ctx.fillStyle = 'rgba(54,40,8,0.92)'; ctx.fill();
      ctx.lineWidth = 4; ctx.strokeStyle = '#facc15'; ctx.stroke();
      ctx.fillStyle = '#fde68a'; ctx.font = '800 20px "Segoe UI", Arial'; ctx.textAlign = 'center';
      ctx.fillText('BEST ANSWER (best)', 785, 456);
      ctx.fillStyle = '#facc15'; ctx.font = '900 60px "Consolas", monospace';
      ctx.fillText(curStep.best > 0 ? `+${curStep.best}` : `${curStep.best}`, 785, 526);

      // Sliding pointer arrow
      const ptrX = kStartX + curStep.i * kGap;
      ctx.save(); ctx.translate(ptrX, kRowY - 108 + Math.sin(t * 7) * 6);
      ctx.fillStyle = '#facc15';
      ctx.beginPath(); ctx.moveTo(0, 24); ctx.lineTo(-20, -10); ctx.lineTo(20, -10); ctx.closePath(); ctx.fill();
      ctx.font = '900 22px "Consolas", monospace'; ctx.textAlign = 'center';
      ctx.fillText(`x=${curStep.x}`, 0, -28); ctx.restore();

      vals.forEach((v, i) => {
        let st = 'dim';
        if (sIdx === kSteps.length - 1 && i >= lastStep.bs && i <= lastStep.be) st = 'gold';
        else if (i === curStep.i) st = curStep.reset ? 'gold' : (curStep.curr < 0 ? 'neg' : 'active');
        else if (i >= curStep.s && i <= curStep.e && i < curStep.i) st = 'active';
        drawKBox(kStartX + i * kGap, kRowY, v, st, i === curStep.i ? 1.14 : (st === 'gold' ? 1.07 : 0.96), i === curStep.i && curStep.reset ? 'RESET' : null);
      });
      drawKBracket(curStep.bs, curStep.be, kRowY + 92, `BEST SUM = ${curStep.best}`, '#facc15');

      roundRect(78, 1010, W - 156, 175, 24);
      ctx.fillStyle = 'rgba(7,25,21,0.94)'; ctx.fill();
      ctx.lineWidth = 3; ctx.strokeStyle = curStep.reset ? '#facc15' : '#34d399'; ctx.stroke();
      ctx.fillStyle = '#d1fae5'; ctx.font = '800 26px "Segoe UI", Arial'; ctx.textAlign = 'center';
      ctx.fillText(curStep.reset ? `FRESH START at index ${curStep.i}!` : `EXTEND running sum at index ${curStep.i}`, W / 2, 1068);
      ctx.fillStyle = curStep.reset ? '#facc15' : '#6ee7b7'; ctx.font = '900 34px "Consolas", monospace';
      ctx.fillText(`max(${curStep.x}, ${curStep.prev} + ${curStep.x}) = ${curStep.curr}`, W / 2, 1134);
    } else if (b.beat_type === 'wrong_guess') {
      vals.forEach((v, i) => {
        const shake = v < 0 ? Math.sin(t * 28 + i) * 5 : 0;
        drawKBox(kStartX + i * kGap + shake, 660, v, v < 0 ? 'neg' : 'dim', v < 0 ? 1.06 : 0.94, v < 0 ? 'DOWN!' : null);
      });
      const totalAll = vals.reduce((a, c) => a + c, 0);
      const maxAbsT = Math.max(7, Math.abs(lastStep.best), Math.abs(totalAll));
      const drawTank = (tx, ty, tw, th, tv, tLabel, col1, col2) => {
        roundRect(tx, ty, tw, th, 24);
        ctx.fillStyle = 'rgba(7,25,21,0.92)'; ctx.fill();
        ctx.lineWidth = 3; ctx.strokeStyle = 'rgba(52,211,153,0.4)'; ctx.stroke();
        const zy = ty + th * 0.72;
        ctx.strokeStyle = 'rgba(255,255,255,0.28)'; ctx.setLineDash([8, 8]);
        ctx.beginPath(); ctx.moveTo(tx + 20, zy); ctx.lineTo(tx + tw - 20, zy); ctx.stroke(); ctx.setLineDash([]);
        const fh = clamp(Math.abs(tv) / maxAbsT) * (th * 0.42);
        const fy = tv >= 0 ? zy - fh : zy;
        const gr = ctx.createLinearGradient(0, fy, 0, fy + fh); gr.addColorStop(0, col1); gr.addColorStop(1, col2);
        roundRect(tx + 54, fy, tw - 108, Math.max(10, fh), 12); ctx.fillStyle = gr; ctx.fill();
        ctx.fillStyle = col1; ctx.font = '900 54px "Consolas", monospace'; ctx.textAlign = 'center';
        ctx.fillText(tv > 0 ? `+${tv}` : `${tv}`, tx + tw / 2, ty + 66);
        ctx.fillStyle = '#d1fae5'; ctx.font = '800 22px "Segoe UI", Arial';
        ctx.fillText(tLabel, tx + tw / 2, ty + th + 34);
      };
      drawTank(105, 860, 400, 340, totalAll, `ADD ALL = ${totalAll} (WRONG)`, '#fb7185', '#9f1239');
      drawTank(575, 860, 400, 340, lastStep.best, `REAL BEST = ${lastStep.best} (RIGHT)`, '#facc15', '#f59e0b');
    } else if (b.beat_type === 'code_drop') {
      vals.forEach((v, i) => {
        const isWin = i >= lastStep.bs && i <= lastStep.be;
        drawKBox(kStartX + i * kGap, kRowY, v, isWin ? 'gold' : 'dim', isWin ? 1.06 : 0.94);
      });
      drawPill(W / 2, 1135, `OUTPUT: ${lastStep.best}`, '#34d399', '#6ee7b7', 'rgba(6,40,32,0.95)', '900 32px "Consolas", monospace', 36, 56);
    } else if (b.beat_type === 'hook') {
      const scanWin = [[0, Math.min(2, vals.length - 1)], [1, Math.min(3, vals.length - 1)], [lastStep.bs, lastStep.be]];
      const sw = scanWin[Math.min(scanWin.length - 1, Math.floor(p * scanWin.length))];
      const swSum = vals.slice(sw[0], sw[1] + 1).reduce((a, c) => a + c, 0);
      vals.forEach((v, i) => {
        const pop = easeOutBack(clamp((p - i * 0.04) / 0.25));
        const inW = i >= sw[0] && i <= sw[1];
        const st = (sw[0] === lastStep.bs && sw[1] === lastStep.be && inW) ? 'gold' : (inW ? 'active' : (v < 0 ? 'neg' : 'normal'));
        drawKBox(kStartX + i * kGap, kRowY + Math.sin(t * 3 + i * 0.6) * (inW ? 8 : 3), v, st, pop * (inW ? 1.08 : 0.96), String(i), pop);
      });
      drawKBracket(sw[0], sw[1], kRowY + 95, `SUM = ${swSum > 0 ? '+' + swSum : swSum}`, sw[0] === lastStep.bs ? '#facc15' : '#34d399');
    } else if (b.beat_type === 'intuition') {
      const resetP = clamp((p - 0.36) / 0.3);
      const tVal = p < 0.36 ? Math.round(lerp(1, -2, p / 0.36)) : Math.round(lerp(0, Math.max(4, vals[lastStep.bs] || 4), clamp((p - 0.45) / 0.3)));
      drawKBox(245, 580, vals[1] ?? 1, 'dim', 1.15, null, 0.45 + 0.55 * (1 - resetP));
      drawKBox(405, 580, vals[2] ?? -3, 'neg', 1.15, 'SUM < 0', 0.35 + 0.65 * (1 - resetP));
      drawKBox(755, 580, vals[lastStep.bs] ?? 4, p > 0.42 ? 'gold' : 'active', 1.32, p > 0.42 ? 'FRESH START!' : 'NEXT');
      drawPill(W / 2, 840, tVal < 0 ? `BAD SUM = ${tVal}  →  RESET!` : `FRESH SUM = +${tVal}`, tVal < 0 ? '#fb7185' : '#facc15', tVal < 0 ? '#fb7185' : '#facc15', 'rgba(7,25,21,0.94)', '900 34px "Consolas", monospace', 38, 66);
      drawPill(W / 2, 995, 'curr = max(x, curr + x)', '#34d399', '#6ee7b7', 'rgba(7,25,21,0.94)', '900 32px "Consolas", monospace', 36, 62);
    } else {
      // Challenge beat
      vals.forEach((v, i) => {
        const pop = easeOutBack(clamp((p - i * 0.06) / 0.24));
        drawKBox(kStartX + i * kGap, kRowY + Math.sin(t * 3 + i) * 7, v, v > 0 ? 'active' : 'neg', pop, i === 0 ? 'TRY!' : null);
      });
      drawPill(W / 2, 980, 'MAX SUBARRAY SUM = ?', '#facc15', '#facc15', 'rgba(66,51,10,0.92)', '900 36px "Consolas", monospace', 42, 70);
    }
  } else if (mode === 'dp_robber' || mode === 'monotonic_stack') {
    const maxAbs = Math.max(1, ...vals.map(Math.abs));
    const unitPx = (maxBarPx * 0.78) / maxAbs;
    const stepW = Math.floor(840 / vals.length);
    const barW = Math.max(40, Math.floor(stepW * 0.74));
    const xStart = Math.floor((W - vals.length * stepW) / 2);
    const curIdx = b.beat_type === 'step_build' ? Math.min(vals.length - 1, Math.floor(clamp(p) * vals.length)) : -1;
    vals.forEach((v, i) => {
      const bx = xStart + i * stepW;
      const isAct = activeSet.has(i);
      const isCur = i === curIdx;
      const grow = (b.beat_type === 'hook') ? easeOutBack(clamp((p - i * 0.06) / 0.35)) : 1;
      const bh = Math.max(18, Math.abs(v) * unitPx * grow);
      const yTop = stageYBot - bh;
      const fillC = isCur ? '#facc15' : (isAct ? '#34d399' : '#1e3a8a');
      roundRect(bx, yTop, barW, bh, 14);
      ctx.fillStyle = fillC; ctx.globalAlpha = (isAct || isCur) ? 0.96 : 0.65; ctx.fill(); ctx.globalAlpha = 1;
      ctx.strokeStyle = (isAct || isCur) ? '#fef08a' : '#60a5fa'; ctx.lineWidth = (isAct || isCur) ? 4 : 2; ctx.stroke();
      ctx.fillStyle = '#ffffff'; ctx.font = '900 26px "Consolas", monospace'; ctx.textAlign = 'center';
      ctx.fillText(String(v), bx + barW / 2, yTop - 16);
      if (isAct && !b.show_code_card) {
        drawPill(bx + barW / 2, stageYBot + 36, mode === 'dp_robber' ? 'PICK' : 'TOP', '#34d399', '#34d399', 'rgba(6,40,32,0.92)', '800 17px Arial', 12, 28);
      }
      if (isCur && !b.show_code_card) {
        ctx.save(); ctx.translate(bx + barW / 2, yTop - 52 + Math.sin(t * 7) * 5);
        ctx.fillStyle = '#facc15'; ctx.beginPath(); ctx.moveTo(0, 18); ctx.lineTo(-15, -6); ctx.lineTo(15, -6); ctx.closePath(); ctx.fill();
        ctx.restore();
      }
    });
    if (!b.show_code_card) {
      const outTxt = b.expected_output || SPEC.expected_output || '';
      drawPill(W / 2, 420, mode === 'dp_robber' ? `BEST TOTAL = ${outTxt}` : `ANSWER = ${outTxt}`, '#facc15', '#facc15', 'rgba(54,40,8,0.94)', '900 28px "Consolas", monospace', 30, 54);
    }
  } else if (mode === 'intervals_gantt') {
    const pairs = [];
    for (let i = 0; i < vals.length; i += 2) pairs.push([vals[i], vals[i + 1] ?? vals[i] + 2]);
    const showMerged = (b.beat_type === 'step_build' && p > 0.45) || b.beat_type === 'code_drop';
    const mergedPairs = (SPEC.problem_index === 8 && showMerged) ? [[1, 6], [8, 10], [15, 18]] : pairs;
    const minT = 0, maxT = Math.max(6, ...vals);
    const leftX = 125, rightX = 955;
    const rowH = 58, topY = stageYBot - maxBarPx * 0.72;
    ctx.strokeStyle = '#64748b'; ctx.lineWidth = 3;
    ctx.beginPath(); ctx.moveTo(leftX, stageYBot - 40); ctx.lineTo(rightX, stageYBot - 40); ctx.stroke();
    // Moving timeline scanner bar
    if (b.beat_type === 'step_build') {
      const scanX = leftX + clamp(p) * (rightX - leftX);
      ctx.save(); ctx.strokeStyle = '#facc15'; ctx.lineWidth = 3; ctx.setLineDash([8, 6]);
      ctx.beginPath(); ctx.moveTo(scanX, topY - 24); ctx.lineTo(scanX, stageYBot - 40); ctx.stroke();
      ctx.setLineDash([]); ctx.restore();
    }
    mergedPairs.forEach(([s, e], idx) => {
      const x1 = leftX + ((s - minT) / maxT) * (rightX - leftX);
      const x2 = leftX + ((e - minT) / maxT) * (rightX - leftX);
      const ry = topY + idx * 82;
      const bw = Math.max(64, x2 - x1);
      const isAct = activeSet.has(idx) || showMerged;
      roundRect(x1, ry, bw, rowH, 16);
      ctx.fillStyle = isAct ? 'rgba(52, 211, 153, 0.90)' : 'rgba(56, 189, 248, 0.78)';
      ctx.fill();
      ctx.strokeStyle = isAct ? '#facc15' : '#bae6fd'; ctx.lineWidth = 3.5; ctx.stroke();
      ctx.fillStyle = '#040b1e'; ctx.font = '900 23px "Consolas", monospace'; ctx.textAlign = 'center';
      ctx.fillText(`[${s}, ${e}]`, x1 + bw / 2, ry + 36);
    });
    if (!b.show_code_card) {
      drawPill(W / 2, 420, showMerged ? 'OVERLAPS MERGED!' : 'CHECK FOR OVERLAPS', showMerged ? '#34d399' : '#facc15', showMerged ? '#34d399' : '#facc15', 'rgba(7,25,21,0.94)', '900 26px "Segoe UI", Arial', 28, 52);
    }
  } else if (mode === 'grid_islands') {
    const dim = vals.length >= 16 ? 4 : 2;
    const cell = dim === 4 ? 108 : 158;
    const gap = 14;
    const totalW = dim * cell + (dim - 1) * gap;
    const gx = (W - totalW) / 2, gy = stageYBot - totalW - 65;
    const waveN = b.beat_type === 'step_build' ? Math.floor(clamp(p) * dim * dim * 1.15) : dim * dim;
    let landSeen = 0;
    for (let r = 0; r < dim; r++) {
      for (let c = 0; c < dim; c++) {
        const idx = r * dim + c;
        const isLand = vals[idx] === 1;
        const visited = idx <= waveN;
        if (isLand && visited) landSeen++;
        const isAct = activeSet.has(idx) && visited;
        const cx = gx + c * (cell + gap), cy = gy + r * (cell + gap);
        const pulse = isAct ? 1 + Math.sin(t * 6 + idx) * 0.04 : 1;
        ctx.save(); ctx.translate(cx + cell / 2, cy + cell / 2); ctx.scale(pulse, pulse);
        roundRect(-cell / 2, -cell / 2, cell, cell, 18);
        ctx.fillStyle = isLand ? (visited ? '#10b981' : '#065f46') : 'rgba(15, 45, 118, 0.78)';
        ctx.fill();
        ctx.strokeStyle = isAct ? '#facc15' : (isLand ? '#6ee7b7' : '#38bdf8');
        ctx.lineWidth = isAct ? 4.5 : (isLand ? 3 : 1.5); ctx.stroke();
        ctx.fillStyle = isLand ? '#022c22' : '#93c5fd'; ctx.font = '900 32px "Consolas", monospace'; ctx.textAlign = 'center';
        ctx.fillText(isLand ? '1' : '0', 0, 11);
        ctx.restore();
      }
    }
    if (!b.show_code_card) {
      const targetOut = b.expected_output || SPEC.expected_output || '';
      drawPill(295, 420, `LAND CELLS: ${landSeen}`, '#34d399', '#34d399', 'rgba(6,40,32,0.94)', '900 26px "Consolas", monospace', 26, 50);
      drawPill(785, 420, `ISLANDS: ${targetOut}`, '#facc15', '#facc15', 'rgba(54,40,8,0.94)', '900 26px "Consolas", monospace', 26, 50);
    }
  } else if (mode === 'min_heap') {
    const disp = vals.slice(0, 7);
    const coords = [
      [W/2, stageYBot - 430],
      [W/2 - 200, stageYBot - 295], [W/2 + 200, stageYBot - 295],
      [W/2 - 300, stageYBot - 160], [W/2 - 100, stageYBot - 160],
      [W/2 + 100, stageYBot - 160], [W/2 + 300, stageYBot - 160],
    ];
    // Tree edges
    ctx.save(); ctx.strokeStyle = 'rgba(110,231,183,0.45)'; ctx.lineWidth = 4;
    for (let i = 1; i < disp.length; i++) {
      const par = Math.floor((i - 1) / 2);
      ctx.beginPath(); ctx.moveTo(coords[par][0], coords[par][1]); ctx.lineTo(coords[i][0], coords[i][1]); ctx.stroke();
    }
    ctx.restore();
    disp.forEach((v, i) => {
      const [cx, cy] = coords[i];
      const isRoot = i === 0;
      const isAct = activeSet.has(i) || isRoot;
      const sc = isRoot ? 1 + Math.sin(t * 4.5) * 0.06 : 1;
      ctx.save(); ctx.translate(cx, cy); ctx.scale(sc, sc);
      ctx.beginPath(); ctx.arc(0, 0, isRoot ? 46 : 38, 0, Math.PI * 2);
      ctx.fillStyle = isRoot ? '#facc15' : (isAct ? '#34d399' : '#1e3a8a'); ctx.fill();
      ctx.strokeStyle = isRoot ? '#fef08a' : '#6ee7b7'; ctx.lineWidth = 4; ctx.stroke();
      ctx.fillStyle = isRoot || isAct ? '#022c22' : '#ffffff';
      ctx.font = '900 30px "Consolas", monospace'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText(String(v), 0, 2);
      ctx.restore();
    });
    const heapOut = b.expected_output || SPEC.expected_output || '';
    if (!b.show_code_card) {
      drawPill(W / 2, 420, heapOut ? `ROOT MIN / OUTPUT = ${heapOut}` : 'MIN-HEAP TREE', '#facc15', '#facc15', 'rgba(54,40,8,0.94)', '900 28px "Consolas", monospace', 30, 54);
    }
  } else {
    // 70/30 Animated Tile Strip for stack_brackets, prefix_array, dp_coins, binary_search, sliding_window_chars
    const n = vals.length;
    const stepW = Math.min(116, Math.floor(880 / Math.max(1, n)));
    const boxW = Math.max(58, Math.floor(stepW * 0.85));
    const xStart = Math.floor((W - n * stepW) / 2 + (stepW - boxW) / 2);
    const tileY = stageYBot - 255;
    const curI = b.beat_type === 'step_build' ? Math.min(n - 1, Math.floor(clamp(p) * n)) : -1;
    for (let i = 0; i < n; i++) {
      const bx = xStart + i * stepW;
      const pop = (b.beat_type === 'hook') ? easeOutBack(clamp((p - i * 0.05) / 0.3)) : 1;
      const revealDone = (b.beat_type !== 'step_build') || (i <= curI);
      const isAct = activeSet.has(i) && revealDone;
      const isCur = i === curI;
      ctx.save(); ctx.translate(bx + boxW / 2, tileY + boxW / 2); ctx.scale(pop * (isCur ? 1.12 : 1), pop * (isCur ? 1.12 : 1));
      roundRect(-boxW / 2, -boxW / 2, boxW, boxW + 12, 16);
      ctx.fillStyle = isCur ? '#facc15' : (isAct ? 'rgba(52, 211, 153, 0.92)' : 'rgba(20, 56, 130, 0.86)');
      ctx.fill();
      ctx.strokeStyle = isCur ? '#fef08a' : (isAct ? '#facc15' : '#38bdf8');
      ctx.lineWidth = (isAct || isCur) ? 4 : 2; ctx.stroke();
      const lbl = (vlabels[i] !== undefined) ? String(vlabels[i]) : String(vals[i]);
      ctx.fillStyle = (isAct || isCur) ? '#042f2e' : '#ffffff';
      ctx.font = `900 ${lbl.length > 2 ? 22 : 30}px "Consolas", monospace`;
      ctx.textAlign = 'center';
      ctx.fillText(lbl, 0, 10);
      ctx.restore();
      if (isCur && !b.show_code_card) {
        ctx.save(); ctx.translate(bx + boxW / 2, tileY - 26 + Math.sin(t * 7) * 5);
        ctx.fillStyle = '#facc15'; ctx.beginPath(); ctx.moveTo(0, 18); ctx.lineTo(-14, -6); ctx.lineTo(14, -6); ctx.closePath(); ctx.fill();
        ctx.restore();
      }
      ctx.fillStyle = '#94a3b8'; ctx.font = '700 18px "Consolas", monospace'; ctx.textAlign = 'center';
      ctx.fillText(String(i), bx + boxW / 2, tileY + boxW + 40);
    }
    if (b.beat_type === 'step_build' && b.coin_badges) {
      for (const [kStr, lbl] of Object.entries(b.coin_badges)) {
        const k = parseInt(kStr, 10);
        if (k >= 0 && k < n && k <= curI) {
          drawGoldCoin(xStart + k * stepW + boxW / 2, tileY - 72, lbl, 1, false);
        }
      }
    }
    if (!b.show_code_card && (b.expected_output || SPEC.expected_output)) {
      const eo = b.expected_output || SPEC.expected_output;
      drawPill(W / 2, 420, `TARGET OUTPUT = ${eo}`, '#facc15', '#facc15', 'rgba(54,40,8,0.94)', '900 26px "Consolas", monospace', 28, 50);
    }
  }

  // Beat 6 Speech Bubble & Strong PDF CTA Pill (never overlaps ASS karaoke subtitles around y=1560)
  if (b.beat_type === 'challenge') {
    ctx.save();
    roundRect(235, 365, 118, 66, 18);
    ctx.fillStyle = '#ffffff'; ctx.shadowColor = '#22d3ee'; ctx.shadowBlur = 14; ctx.fill();
    ctx.beginPath(); ctx.moveTo(260, 431); ctx.lineTo(290, 431); ctx.lineTo(255, 456); ctx.closePath(); ctx.fill();
    ctx.shadowBlur = 0; ctx.fillStyle = '#040b1e';
    for (const dx of [270, 294, 318]) {
      ctx.beginPath(); ctx.arc(dx, 398, 5, 0, Math.PI*2); ctx.fill();
    }
    ctx.restore();
    drawPill(W/2, 1345, "COMMENT 'PDF' FOR FULL NOTES  •  FOLLOW US", '#facc15', '#facc15', 'rgba(8, 18, 46, 0.94)', '800 26px "Segoe UI", Arial', 30, 52);
  }

  ctx.restore();
};

window.renderBatch = (startFrame, count, fps) => {
  const frames = [];
  for (let i = 0; i < count; i++) {
    window.renderAtTime((startFrame + i) / fps);
    frames.push(ctx.canvas.toDataURL('image/jpeg', 0.92).slice(23));
  }
  return frames;
};
</script>
</body>
</html>
"""


def render_30fps_canvas_video(
    pkg: DSAProblemPackage,
    beat_timings: List[Tuple[DSABeatSpec, float, float]],
    out_silent_mp4: Path,
) -> Path:
    """Render true continuous 30fps 1080x1920 frames in Chromium Canvas and pipe straight into FFmpeg."""
    ffmpeg_bin = get_ffmpeg_binary()
    total_dur = beat_timings[-1][2]
    total_frames = max(1, int(round(total_dur * FPS)))

    spec_payload = {
        "problem_index": pkg.problem_index,
        "title": pkg.title,
        "series_badge": pkg.series_badge,
        "expected_output": pkg.expected_output,
        "time_complexity": pkg.time_complexity,
        "space_complexity": pkg.space_complexity,
        "beats": [
            {
                **b.model_dump(),
                "t0": round(t0, 4),
                "t1": round(t1, 4),
            }
            for b, t0, t1 in beat_timings
        ],
    }
    html = _CANVAS_HTML_TEMPLATE.replace("__SPEC_JSON__", json.dumps(spec_payload, ensure_ascii=False))

    out_silent_mp4.parent.mkdir(parents=True, exist_ok=True)
    proc = subprocess.Popen(
        [
            ffmpeg_bin, "-y",
            "-f", "image2pipe", "-vcodec", "mjpeg", "-framerate", str(FPS), "-i", "-",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-threads", "2",
            str(out_silent_mp4),
        ],
        stdin=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    assert proc.stdin is not None

    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(
                args=["--no-sandbox", "--disable-dev-shm-usage", "--disable-setuid-sandbox", "--disable-gpu"]
            )
            page = browser.new_page(viewport={"width": WIDTH, "height": HEIGHT})
            page.set_content(html, wait_until="load")
            batch_size = 12
            for start_f in range(0, total_frames, batch_size):
                cnt = min(batch_size, total_frames - start_f)
                b64_frames = page.evaluate(f"window.renderBatch({start_f}, {cnt}, {FPS})")
                for b64 in b64_frames:
                    proc.stdin.write(base64.b64decode(b64))
            browser.close()
    finally:
        proc.stdin.close()
        err_out = proc.stderr.read().decode("utf-8", errors="ignore") if proc.stderr else ""
        if proc.wait() != 0:
            raise RuntimeError(f"FFmpeg canvas mjpeg encode failed: {err_out[-500:]}")

    return out_silent_mp4

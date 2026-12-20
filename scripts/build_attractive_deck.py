"""Generate an attractive 10-slide KnowledgeHub business presentation PDF via Chrome headless."""
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
TMP_HTML = ROOT / "tmp" / "attractive_deck.html"
OUT_PDF = ROOT / "output" / "pdf" / "KnowledgeHub_Business_Presentation_10_Slides.pdf"
ROOT_PDF = ROOT / "KnowledgeHub_Business_Presentation_10_Slides.pdf"

TMP_HTML.parent.mkdir(parents=True, exist_ok=True)
OUT_PDF.parent.mkdir(parents=True, exist_ok=True)

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
EDGE_PATH = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>KnowledgeHub | Business Presentation</title>
<style>
  @page {
    size: 1200px 675px;
    margin: 0;
  }
  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }
  html, body {
    width: 1200px;
    font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, sans-serif;
    background: #F2F7F9;
    color: #132F3D;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }
  .slide {
    position: relative;
    width: 1200px;
    height: 675px;
    overflow: hidden;
    background: linear-gradient(180deg, #F6FAFC 0%, #EEF5F8 100%);
    page-break-after: always;
    break-after: page;
  }
  .slide:last-child {
    page-break-after: auto;
    break-after: auto;
  }
  .top-stripe {
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 8px;
    background: linear-gradient(90deg, #076D72 0%, #0EA5A4 55%, #1E4E68 100%);
  }
  .header {
    padding: 26px 44px 12px 44px;
    border-bottom: 1.5px solid #D2E1E8;
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
  }
  .eyebrow {
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.5px;
    color: #087E82;
    text-transform: uppercase;
    margin-bottom: 4px;
  }
  .title {
    font-size: 28px;
    font-weight: 700;
    color: #0F2C3A;
    line-height: 1.15;
  }
  .subtitle {
    font-size: 14.5px;
    color: #496270;
    margin-top: 3px;
  }
  .header-pill {
    background: #E2F4F1;
    color: #076D72;
    border: 1px solid #B7E2DC;
    font-size: 11.5px;
    font-weight: 700;
    padding: 5px 12px;
    border-radius: 999px;
    letter-spacing: 0.4px;
  }

  .body-area {
    position: relative;
    padding: 16px 44px 0 44px;
    height: 452px;
  }

  .takeaway {
    position: absolute;
    left: 44px;
    right: 44px;
    bottom: 34px;
    height: 54px;
    background: linear-gradient(90deg, #DFF2EF 0%, #EAF6F8 100%);
    border: 1px solid #BCE0DA;
    border-left: 5px solid #087E82;
    border-radius: 10px;
    display: flex;
    align-items: center;
    padding: 0 18px;
    gap: 16px;
    box-shadow: 0 2px 8px rgba(17, 45, 59, 0.05);
  }
  .takeaway-tag {
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1px;
    color: #076D72;
    background: #FFFFFF;
    padding: 4px 10px;
    border-radius: 6px;
    border: 1px solid #BCE0DA;
    white-space: nowrap;
  }
  .takeaway-text {
    font-size: 13.5px;
    font-weight: 600;
    color: #133443;
    line-height: 1.3;
  }

  .footer {
    position: absolute;
    left: 44px;
    right: 44px;
    bottom: 10px;
    display: flex;
    justify-content: space-between;
    font-size: 11px;
    color: #5A7380;
  }
  .footer .page-num {
    font-weight: 700;
    color: #087E82;
  }

  /* Common cards & panels */
  .grid-with-panel {
    display: grid;
    grid-template-columns: 790px 300px;
    gap: 22px;
    height: 100%;
  }
  .diagram-box {
    position: relative;
    height: 100%;
  }
  .side-panel {
    background: #FFFFFF;
    border: 1px solid #CADAE2;
    border-top: 4px solid #087E82;
    border-radius: 12px;
    padding: 18px 18px;
    box-shadow: 0 6px 18px rgba(17, 45, 59, 0.06);
    display: flex;
    flex-direction: column;
    gap: 14px;
  }
  .side-panel h3 {
    font-size: 16px;
    font-weight: 700;
    color: #087E82;
    padding-bottom: 6px;
    border-bottom: 1px solid #E5EEF2;
  }
  .panel-item h4 {
    font-size: 14px;
    font-weight: 700;
    color: #132F3D;
    margin-bottom: 3px;
  }
  .panel-item p {
    font-size: 12.8px;
    color: #496270;
    line-height: 1.42;
  }

  .node {
    position: absolute;
    border-radius: 11px;
    padding: 12px 15px;
    border: 1.2px solid #C3D5DE;
    box-shadow: 0 4px 12px rgba(17, 45, 59, 0.06);
    display: flex;
    flex-direction: column;
    justify-content: center;
  }
  .node.blue {
    background: linear-gradient(180deg, #EDF4FB 0%, #E2ECF7 100%);
    border-color: #BDD0E4;
  }
  .node.pale {
    background: linear-gradient(180deg, #E8F6F4 0%, #DAF0EC 100%);
    border-color: #B4DDD6;
  }
  .node.gold {
    background: linear-gradient(180deg, #FDF5E6 0%, #F8E9CD 100%);
    border-color: #E6CE9E;
  }
  .node.white {
    background: #FFFFFF;
    border-color: #C8D8DF;
  }
  .node-title {
    font-size: 15px;
    font-weight: 700;
    color: #112D3B;
    margin-bottom: 3px;
  }
  .node-detail {
    font-size: 12.5px;
    color: #47606E;
    line-height: 1.35;
  }
  .section-tag {
    position: absolute;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1px;
    color: #087E82;
    text-transform: uppercase;
  }
  svg.arrows {
    position: absolute;
    top: 0; left: 0;
    width: 100%;
    height: 100%;
    pointer-events: none;
  }

  /* SLIDE 1: Business Presentation Hero */
  .hero-card {
    height: 438px;
    border-radius: 16px;
    background: linear-gradient(135deg, #0E2735 0%, #163E4F 58%, #0E545B 100%);
    color: #FFFFFF;
    padding: 32px 36px;
    display: grid;
    grid-template-columns: 1.25fr 0.95fr;
    gap: 32px;
    box-shadow: 0 12px 30px rgba(14, 39, 53, 0.18);
    position: relative;
    overflow: hidden;
  }
  .hero-glow {
    position: absolute;
    width: 380px; height: 380px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(124,224,208,0.16) 0%, rgba(124,224,208,0) 70%);
    top: -120px; right: -80px;
  }
  .hero-badge {
    display: inline-block;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1.4px;
    color: #7CE0D0;
    background: rgba(124, 224, 208, 0.12);
    border: 1px solid rgba(124, 224, 208, 0.35);
    padding: 5px 12px;
    border-radius: 999px;
    margin-bottom: 14px;
  }
  .hero-title {
    font-size: 38px;
    font-weight: 800;
    line-height: 1.1;
    margin-bottom: 12px;
    color: #FFFFFF;
  }
  .hero-desc {
    font-size: 17px;
    line-height: 1.45;
    color: #D9E9EE;
    margin-bottom: 20px;
  }
  .scope-box {
    background: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(124, 224, 208, 0.25);
    border-radius: 12px;
    padding: 14px 16px;
    margin-bottom: 18px;
  }
  .scope-box h4 {
    font-size: 13px;
    font-weight: 700;
    color: #7CE0D0;
    text-transform: uppercase;
    letter-spacing: 0.8px;
    margin-bottom: 5px;
  }
  .scope-box p {
    font-size: 13.5px;
    line-height: 1.45;
    color: #DCEBED;
  }
  .kpi-row {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 10px;
  }
  .kpi-pill {
    background: rgba(9, 28, 38, 0.45);
    border: 1px solid rgba(255, 255, 255, 0.14);
    border-radius: 10px;
    padding: 10px 12px;
  }
  .kpi-val {
    font-size: 16px;
    font-weight: 800;
    color: #7CE0D0;
  }
  .kpi-lbl {
    font-size: 11px;
    color: #C7DEE3;
    margin-top: 2px;
  }

  .hero-flow {
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 14px;
    position: relative;
    z-index: 1;
  }
  .hero-step {
    background: rgba(255, 255, 255, 0.09);
    border: 1px solid rgba(124, 224, 208, 0.3);
    border-radius: 12px;
    padding: 16px 18px;
    display: flex;
    align-items: center;
    gap: 14px;
  }
  .hero-step-num {
    width: 36px; height: 36px;
    border-radius: 10px;
    background: #0EA5A4;
    color: #FFFFFF;
    font-weight: 800;
    font-size: 16px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }
  .hero-step h4 {
    font-size: 17px;
    font-weight: 700;
    color: #FFFFFF;
  }
  .hero-step p {
    font-size: 13px;
    color: #C6E3E4;
    margin-top: 2px;
  }
  .hero-arrow {
    text-align: center;
    color: #7CE0D0;
    font-size: 16px;
    font-weight: 800;
    line-height: 0.7;
  }

  /* SLIDE 2: Graphic User Story */
  .story-layout {
    display: grid;
    grid-template-rows: 196px 226px;
    gap: 16px;
  }
  .compare-grid {
    display: grid;
    grid-template-columns: 1fr 56px 1fr;
    align-items: stretch;
  }
  .compare-card {
    border-radius: 12px;
    padding: 16px 20px;
    box-shadow: 0 5px 15px rgba(17, 45, 59, 0.06);
  }
  .compare-card.before {
    background: #FFF8F6;
    border: 1px solid #F0C9C2;
    border-left: 5px solid #C95B49;
  }
  .compare-card.after {
    background: #F1FBF9;
    border: 1px solid #B6E1DA;
    border-left: 5px solid #087E82;
  }
  .compare-head {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 10px;
  }
  .compare-head h3 {
    font-size: 16px;
    font-weight: 800;
  }
  .before .compare-head h3 { color: #A63E2E; }
  .after .compare-head h3 { color: #076D72; }
  .compare-list {
    list-style: none;
    display: flex;
    flex-direction: column;
    gap: 7px;
  }
  .compare-list li {
    font-size: 13px;
    color: #2E4855;
    display: flex;
    align-items: flex-start;
    gap: 8px;
    line-height: 1.35;
  }
  .vs-badge {
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .vs-circle {
    width: 38px; height: 38px;
    border-radius: 50%;
    background: #0F2C3A;
    color: #7CE0D0;
    font-weight: 800;
    font-size: 13px;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 4px 10px rgba(15, 44, 58, 0.2);
  }

  .journey-box {
    background: #FFFFFF;
    border: 1px solid #CADAE2;
    border-radius: 12px;
    padding: 14px 18px;
    box-shadow: 0 5px 15px rgba(17, 45, 59, 0.05);
  }
  .journey-title {
    font-size: 13px;
    font-weight: 800;
    color: #087E82;
    text-transform: uppercase;
    letter-spacing: 0.9px;
    margin-bottom: 12px;
    display: flex;
    justify-content: space-between;
  }
  .journey-steps {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 14px;
  }
  .j-card {
    border-radius: 10px;
    padding: 12px 13px;
    border: 1px solid #CFE0E8;
    background: linear-gradient(180deg, #F8FBFD 0%, #EEF5F9 100%);
    position: relative;
  }
  .j-card.highlight {
    background: linear-gradient(180deg, #E8F7F4 0%, #DAF1EC 100%);
    border-color: #A7DBD2;
  }
  .j-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 8px;
  }
  .j-num {
    font-size: 11px;
    font-weight: 800;
    color: #FFFFFF;
    background: #087E82;
    padding: 2px 8px;
    border-radius: 999px;
  }
  .j-card h4 {
    font-size: 14px;
    font-weight: 700;
    color: #112D3B;
    margin-bottom: 4px;
  }
  .j-card p {
    font-size: 12px;
    color: #48616E;
    line-height: 1.38;
  }

  /* Implementation workflow rows */
  .impl-row {
    display: grid;
    grid-template-columns: 470px 44px 1fr;
    align-items: center;
    margin-bottom: 11px;
  }
  .impl-card {
    border-radius: 10px;
    padding: 11px 16px;
    border: 1.2px solid #C3D5DE;
    box-shadow: 0 3px 10px rgba(17, 45, 59, 0.05);
    height: 68px;
    display: flex;
    flex-direction: column;
    justify-content: center;
  }
  .impl-card.blue { background: linear-gradient(180deg, #EDF4FB 0%, #E2ECF7 100%); border-color: #BDD0E4; }
  .impl-card.pale { background: linear-gradient(180deg, #E8F6F4 0%, #DAF0EC 100%); border-color: #B4DDD6; }
  .impl-card.gold { background: linear-gradient(180deg, #FDF5E6 0%, #F8E9CD 100%); border-color: #E6CE9E; }
  .impl-arrow {
    text-align: center;
    color: #087E82;
    font-size: 20px;
    font-weight: 800;
  }
</style>
</head>
<body>

<!-- ==================== SLIDE 1: BUSINESS PRESENTATION ==================== -->
<div class="slide">
  <div class="top-stripe"></div>
  <div class="header">
    <div>
      <div class="eyebrow">KnowledgeHub  /  Business Presentation</div>
      <div class="title">KnowledgeHub</div>
      <div class="subtitle">Motor insurance claims assessment &amp; policy intelligence workspace</div>
    </div>
    <div class="header-pill">EXECUTIVE OVERVIEW</div>
  </div>
  <div class="body-area">
    <div class="hero-card">
      <div class="hero-glow"></div>
      <div style="position:relative; z-index:1; display:flex; flex-direction:column; justify-content:center;">
        <div class="hero-badge">BUSINESS PRESENTATION  •  MOTOR CLAIMS</div>
        <div class="hero-title" style="font-size:42px; margin-bottom:16px;">Claims assessment,<br/>made simple.</div>
        <div class="hero-desc" style="font-size:18.5px; margin-bottom:26px;">
          One workspace for claims officers and reviewers to check policy cover, evidence, and repair estimates — with exact document proof.
        </div>
        <div class="scope-box" style="margin-bottom:0; padding:16px 20px;">
          <h4>Project Scope</h4>
          <p style="font-size:14.5px;">Preliminary claim assessments, policy Q&amp;A, and human review records using training data. Payments and repair approvals are outside scope.</p>
        </div>
      </div>

      <div class="hero-flow">
        <div class="hero-step">
          <div class="hero-step-num">1</div>
          <div>
            <h4>Claim facts</h4>
            <p>Policy, vehicle, and incident details loaded cleanly</p>
          </div>
        </div>
        <div class="hero-arrow">↓</div>
        <div class="hero-step">
          <div class="hero-step-num">2</div>
          <div>
            <h4>Assessment</h4>
            <p>Deterministic rules, specialist checks, and cited sources</p>
          </div>
        </div>
        <div class="hero-arrow">↓</div>
        <div class="hero-step">
          <div class="hero-step-num">3</div>
          <div>
            <h4>Human review</h4>
            <p>Approve, override, or request info with full audit record</p>
          </div>
        </div>
      </div>
    </div>
  </div>
  <div class="takeaway">
    <span class="takeaway-tag">KEY POINT</span>
    <span class="takeaway-text">KnowledgeHub brings claim facts and policy evidence together for a preliminary assessment. A human reviewer records the decision.</span>
  </div>
  <div class="footer">
    <span>Motor claims  |  Business presentation</span>
    <span class="page-num">01 / 10</span>
  </div>
</div>

<!-- ==================== SLIDE 2: GRAPHIC USER STORY ==================== -->
<div class="slide">
  <div class="top-stripe"></div>
  <div class="header">
    <div>
      <div class="eyebrow">KnowledgeHub  /  User Story</div>
      <div class="title">How KnowledgeHub makes claims work easier</div>
      <div class="subtitle">Turning manual policy hunting into a guided, cited, audit-ready workflow</div>
    </div>
    <div class="header-pill">USER STORY  •  CLM-1004</div>
  </div>
  <div class="body-area">
    <div class="story-layout">
      <div class="compare-grid">
        <div class="compare-card before">
          <div class="compare-head">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
              <circle cx="12" cy="12" r="10" fill="#F9DBD6" stroke="#C95B49" stroke-width="1.8"/>
              <path d="M15 9L9 15M9 9l6 6" stroke="#A63E2E" stroke-width="2" stroke-linecap="round"/>
            </svg>
            <h3>Before (All Manual Work)</h3>
          </div>
          <ul class="compare-list">
            <li><strong>Slow searching:</strong> Staff had to flip through dozens of policy and guideline PDFs by hand.</li>
            <li><strong>Manual checks:</strong> Coverage, limits, and repair estimates were checked one by one.</li>
            <li><strong>Hard to track:</strong> Missing documents and review notes were scattered across files.</li>
          </ul>
        </div>

        <div class="vs-badge"><div class="vs-circle">VS</div></div>

        <div class="compare-card after">
          <div class="compare-head">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
              <circle cx="12" cy="12" r="10" fill="#C7EDE7" stroke="#087E82" stroke-width="1.8"/>
              <path d="M7.5 12.5l3 3 6-6.5" stroke="#076D72" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
            <h3>Now with KnowledgeHub (Automated &amp; Simpler)</h3>
          </div>
          <ul class="compare-list">
            <li><strong>Instant answers:</strong> Policies are searched in seconds with exact page numbers shown.</li>
            <li><strong>Auto-ready drafts:</strong> The system checks rules and evidence to prepare the full summary.</li>
            <li><strong>One clear record:</strong> Officers submit, reviewers decide, and every decision stays saved.</li>
          </ul>
        </div>
      </div>

      <div class="journey-box">
        <div class="journey-title">
          <span>How It Works in Practice: Handling Claim CLM-1004</span>
          <span style="color:#496270; font-weight:600; text-transform:none;">Front bumper collision • POLICY-5004</span>
        </div>
        <div class="journey-steps">
          <div class="j-card">
            <div class="j-top">
              <span class="j-num">STEP 1</span>
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none"><rect x="4" y="3" width="16" height="18" rx="2.5" stroke="#087E82" stroke-width="1.8"/><path d="M8 8h8M8 12h8M8 16h5" stroke="#087E82" stroke-width="1.8" stroke-linecap="round"/></svg>
            </div>
            <h4>Pick a Claim</h4>
            <p>Officer selects <strong>CLM-1004</strong>. Policy and accident details load right away.</p>
          </div>
          <div class="j-card highlight">
            <div class="j-top">
              <span class="j-num">STEP 2</span>
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none"><circle cx="11" cy="11" r="6.5" stroke="#087E82" stroke-width="1.8"/><path d="M16 16l4.5 4.5" stroke="#087E82" stroke-width="2" stroke-linecap="round"/></svg>
            </div>
            <h4>Auto-Check Everything</h4>
            <p>System checks policy rules, repair costs, and required photos in seconds.</p>
          </div>
          <div class="j-card">
            <div class="j-top">
              <span class="j-num">STEP 3</span>
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none"><path d="M4 12h14M13 7l5 5-5 5" stroke="#087E82" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>
            </div>
            <h4>Send for Review</h4>
            <p>Officer checks the ready-made draft and sends it to the reviewer queue.</p>
          </div>
          <div class="j-card highlight">
            <div class="j-top">
              <span class="j-num">STEP 4</span>
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none"><path d="M12 3l7 3v5c0 4.5-3 8.2-7 9.8-4-1.6-7-5.3-7-9.8V6l7-3z" stroke="#087E82" stroke-width="1.8"/><path d="M9 12l2 2 4-4" stroke="#087E82" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>
            </div>
            <h4>Approve &amp; Save</h4>
            <p>Reviewer checks the proof, records the final decision, and locks the record.</p>
          </div>
        </div>
      </div>
    </div>
  </div>
  <div class="takeaway">
    <span class="takeaway-tag">KEY POINT</span>
    <span class="takeaway-text">KnowledgeHub replaces hours of manual checking with instant, cited summaries while keeping final decisions in human hands.</span>
  </div>
  <div class="footer">
    <span>Motor claims  |  User story</span>
    <span class="page-num">02 / 10</span>
  </div>
</div>

<!-- ==================== SLIDE 3: HIGH LEVEL SYSTEM ARCHITECTURE ==================== -->
<div class="slide">
  <div class="top-stripe"></div>
  <div class="header">
    <div>
      <div class="eyebrow">KnowledgeHub  /  Architecture Review</div>
      <div class="title">High level system architecture</div>
      <div class="subtitle">One browser workspace connects to assessment and knowledge services</div>
    </div>
    <div class="header-pill">SYSTEM OVERVIEW</div>
  </div>
  <div class="body-area">
    <div class="grid-with-panel">
      <div class="diagram-box">
        <svg class="arrows" viewBox="0 0 790 440">
          <defs>
            <marker id="arr" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
              <path d="M0,0 L8,4 L0,8 Z" fill="#087E82"/>
            </marker>
          </defs>
          <path d="M350 48 L415 48" stroke="#087E82" stroke-width="2" fill="none" marker-end="url(#arr)"/>
          <path d="M595 82 L595 108 L180 108 L180 130" stroke="#087E82" stroke-width="2" fill="none" marker-end="url(#arr)"/>
          <path d="M595 108 L595 130" stroke="#087E82" stroke-width="2" fill="none" marker-end="url(#arr)"/>
          <path d="M180 225 L180 256 L92 256 L92 288" stroke="#087E82" stroke-width="2" fill="none" marker-end="url(#arr)"/>
          <path d="M180 256 L295 256 L295 288" stroke="#087E82" stroke-width="2" fill="none" marker-end="url(#arr)"/>
          <path d="M595 225 L595 256 L500 256 L500 288" stroke="#087E82" stroke-width="2" fill="none" marker-end="url(#arr)"/>
          <path d="M595 256 L695 256 L695 288" stroke="#087E82" stroke-width="2" fill="none" marker-end="url(#arr)"/>
        </svg>

        <div class="node pale" style="left:10px; top:12px; width:340px; height:70px;">
          <div class="node-title">Web workspace</div>
          <div class="node-detail">Claims, review queue, chat and tracking</div>
        </div>
        <div class="node blue" style="left:415px; top:12px; width:360px; height:70px;">
          <div class="node-title">FastAPI</div>
          <div class="node-detail">Role checks and request routing</div>
        </div>

        <div class="node blue" style="left:10px; top:130px; width:340px; height:95px;">
          <div class="node-title">Assessment workflow</div>
          <div class="node-detail">LangGraph supervisor, specialists and human review</div>
        </div>
        <div class="node pale" style="left:415px; top:130px; width:360px; height:95px;">
          <div class="node-title">Knowledge service</div>
          <div class="node-detail">Role filtered retrieval and grounded generation</div>
        </div>

        <div class="node blue" style="left:10px; top:288px; width:175px; height:120px;">
          <div class="node-title">JSON data</div>
          <div class="node-detail">Claims, policies and rules</div>
        </div>
        <div class="node blue" style="left:205px; top:288px; width:180px; height:120px;">
          <div class="node-title">SQLite</div>
          <div class="node-detail">Review records and checkpoints</div>
        </div>
        <div class="node blue" style="left:405px; top:288px; width:190px; height:120px;">
          <div class="node-title">Chroma</div>
          <div class="node-detail">Document vectors and metadata</div>
        </div>
        <div class="node gold" style="left:615px; top:288px; width:160px; height:120px;">
          <div class="node-title">Gemini</div>
          <div class="node-detail">Model and embeddings</div>
        </div>
      </div>

      <div class="side-panel">
        <h3>Technology choices</h3>
        <div class="panel-item">
          <h4>FastAPI + browser</h4>
          <p>One HTTP service serves the HTML workspace and validated API routes.</p>
        </div>
        <div class="panel-item">
          <h4>LangGraph + LangChain</h4>
          <p>The graph controls the workflow. Chains and tools connect prompts, retrieval and models.</p>
        </div>
        <div class="panel-item">
          <h4>SQLite + Chroma</h4>
          <p>SQLite stores review state. Chroma stores searchable document vectors.</p>
        </div>
      </div>
    </div>
  </div>
  <div class="takeaway">
    <span class="takeaway-tag">KEY POINT</span>
    <span class="takeaway-text">The web workspace sends requests to FastAPI. The API sends claim assessments to LangGraph and policy questions to the knowledge service. Each uses the data stores it needs.</span>
  </div>
  <div class="footer">
    <span>Motor claims  |  Business review</span>
    <span class="page-num">03 / 10</span>
  </div>
</div>

<!-- ==================== SLIDE 4: IMPLEMENTATION WORKFLOW ==================== -->
<div class="slide">
  <div class="top-stripe"></div>
  <div class="header">
    <div>
      <div class="eyebrow">KnowledgeHub  /  Architecture Review</div>
      <div class="title">Implementation workflow</div>
      <div class="subtitle">Document preparation builds the index. Live requests use the API and services.</div>
    </div>
    <div class="header-pill">END-TO-END PIPELINE</div>
  </div>
  <div class="body-area">
    <div style="display:grid; grid-template-columns:470px 44px 1fr; margin-bottom:8px;">
      <div style="font-size:11.5px; font-weight:800; letter-spacing:1px; color:#087E82;">WORKFLOW STEP</div>
      <div></div>
      <div style="font-size:11.5px; font-weight:800; letter-spacing:1px; color:#087E82;">TECHNIQUE AND PURPOSE</div>
    </div>

    <div class="impl-row">
      <div class="impl-card blue"><div class="node-title">1  Load documents</div><div class="node-detail">Read PDF pages and keep source details.</div></div>
      <div class="impl-arrow">→</div>
      <div class="impl-card blue"><div class="node-title">PDF extraction</div><div class="node-detail">pypdf keeps page numbers for citations.</div></div>
    </div>
    <div class="impl-row">
      <div class="impl-card pale"><div class="node-title">2  Split and index</div><div class="node-detail">Create searchable document chunks.</div></div>
      <div class="impl-arrow">→</div>
      <div class="impl-card gold"><div class="node-title">Text splitting and vectors</div><div class="node-detail">Split with overlap. Gemini embeds text and Chroma stores vectors.</div></div>
    </div>
    <div class="impl-row">
      <div class="impl-card blue"><div class="node-title">3  Receive request</div><div class="node-detail">Route a claim or policy question.</div></div>
      <div class="impl-arrow">→</div>
      <div class="impl-card blue"><div class="node-title">FastAPI and Pydantic</div><div class="node-detail">Validate request data and check the user role.</div></div>
    </div>
    <div class="impl-row">
      <div class="impl-card pale"><div class="node-title">4  Run the service</div><div class="node-detail">Assess a claim or search documents.</div></div>
      <div class="impl-arrow">→</div>
      <div class="impl-card gold"><div class="node-title">Python, LangGraph and RAG</div><div class="node-detail">Rules calculate facts. The graph coordinates checks. RAG finds sources.</div></div>
    </div>
    <div class="impl-row">
      <div class="impl-card blue"><div class="node-title">5  Save and return</div><div class="node-detail">Show findings or a cited answer.</div></div>
      <div class="impl-arrow">→</div>
      <div class="impl-card blue"><div class="node-title">SQLite and JSON</div><div class="node-detail">Save review state in SQLite. Read claim facts and rules from JSON.</div></div>
    </div>
  </div>
  <div class="takeaway">
    <span class="takeaway-tag">KEY POINT</span>
    <span class="takeaway-text">Documents are prepared and indexed before users search them. Live requests then use the API, assessment tools or RAG, with review records saved in SQLite.</span>
  </div>
  <div class="footer">
    <span>Motor claims  |  Business review</span>
    <span class="page-num">04 / 10</span>
  </div>
</div>

<!-- ==================== SLIDE 5: RAG ARCHITECTURE ==================== -->
<div class="slide">
  <div class="top-stripe"></div>
  <div class="header">
    <div>
      <div class="eyebrow">KnowledgeHub  /  Architecture Review</div>
      <div class="title">RAG architecture</div>
      <div class="subtitle">Retrieval augmented generation uses source passages to answer policy questions</div>
    </div>
    <div class="header-pill">KNOWLEDGE SERVICE</div>
  </div>
  <div class="body-area">
    <div class="grid-with-panel">
      <div class="diagram-box">
        <svg class="arrows" viewBox="0 0 790 440">
          <defs>
            <marker id="arr5" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
              <path d="M0,0 L8,4 L0,8 Z" fill="#087E82"/>
            </marker>
          </defs>
          <path d="M360 48 L425 48" stroke="#087E82" stroke-width="2" fill="none" marker-end="url(#arr5)"/>
          <path d="M600 84 L600 105 L185 105 L185 126" stroke="#087E82" stroke-width="2" fill="none" marker-end="url(#arr5)"/>
          <path d="M600 105 L600 126" stroke="#087E82" stroke-width="2" fill="none" marker-end="url(#arr5)"/>
          <path d="M185 204 L185 224 L395 224 L395 244" stroke="#087E82" stroke-width="2" fill="none" marker-end="url(#arr5)"/>
          <path d="M600 204 L600 224 L395 224" stroke="#087E82" stroke-width="2" fill="none"/>
          <path d="M395 314 L395 332 L185 332 L185 350" stroke="#087E82" stroke-width="2" fill="none" marker-end="url(#arr5)"/>
          <path d="M360 388 L425 388" stroke="#087E82" stroke-width="2" fill="none" marker-end="url(#arr5)"/>
        </svg>

        <div class="node pale" style="left:10px; top:10px; width:350px; height:74px;">
          <div class="node-title">User question</div>
          <div class="node-detail">Identify the policy question</div>
        </div>
        <div class="node blue" style="left:425px; top:10px; width:350px; height:74px;">
          <div class="node-title">Role filter</div>
          <div class="node-detail">Resolve allowed document access levels</div>
        </div>

        <div class="node blue" style="left:10px; top:126px; width:350px; height:78px;">
          <div class="node-title">Dense retrieval</div>
          <div class="node-detail">Chroma similarity search</div>
        </div>
        <div class="node blue" style="left:425px; top:126px; width:350px; height:78px;">
          <div class="node-title">Lexical retrieval</div>
          <div class="node-detail">BM25 over authorised chunks</div>
        </div>

        <div class="node pale" style="left:220px; top:244px; width:350px; height:70px;">
          <div class="node-title">Rank fusion</div>
          <div class="node-detail">Combine and deduplicate chunk IDs</div>
        </div>

        <div class="node gold" style="left:10px; top:350px; width:350px; height:76px;">
          <div class="node-title">Gemini generation</div>
          <div class="node-detail">Answer using the selected excerpts</div>
        </div>
        <div class="node pale" style="left:425px; top:350px; width:350px; height:76px;">
          <div class="node-title">Verify and cite</div>
          <div class="node-detail">Check quotes, document IDs and pages</div>
        </div>
      </div>

      <div class="side-panel">
        <h3>Techniques and why</h3>
        <div class="panel-item">
          <h4>Dense search</h4>
          <p>Gemini turns text into vectors. Chroma finds passages with similar meaning, even when the words differ.</p>
        </div>
        <div class="panel-item">
          <h4>BM25 + rank fusion</h4>
          <p>BM25 finds exact terms such as policy IDs. Rank fusion combines the two result lists and removes duplicates.</p>
        </div>
        <div class="panel-item">
          <h4>Citation checks</h4>
          <p>Local checks match quotes to document IDs and pages so readers can inspect the source.</p>
        </div>
      </div>
    </div>
  </div>
  <div class="takeaway">
    <span class="takeaway-tag">KEY POINT</span>
    <span class="takeaway-text">RAG searches authorised documents by meaning and keywords, then combines the results. Gemini uses the selected passages, and the system checks the cited quotes.</span>
  </div>
  <div class="footer">
    <span>Motor claims  |  Business review</span>
    <span class="page-num">05 / 10</span>
  </div>
</div>

<!-- ==================== SLIDE 6: LANGGRAPH ARCHITECTURE ==================== -->
<div class="slide">
  <div class="top-stripe"></div>
  <div class="header">
    <div>
      <div class="eyebrow">KnowledgeHub  /  Architecture Review</div>
      <div class="title">LangGraph architecture</div>
      <div class="subtitle">A stateful assessment graph coordinates specialist checks and pauses for human review</div>
    </div>
    <div class="header-pill">ASSESSMENT GRAPH</div>
  </div>
  <div class="body-area">
    <div class="grid-with-panel">
      <div class="diagram-box">
        <svg class="arrows" viewBox="0 0 790 440">
          <defs>
            <marker id="arr6" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
              <path d="M0,0 L8,4 L0,8 Z" fill="#087E82"/>
            </marker>
          </defs>
          <path d="M245 48 L270 48" stroke="#087E82" stroke-width="2" fill="none" marker-end="url(#arr6)"/>
          <path d="M505 48 L530 48" stroke="#087E82" stroke-width="2" fill="none" marker-end="url(#arr6)"/>
          <path d="M652 84 L652 106 L185 106 L185 128" stroke="#087E82" stroke-width="2" fill="none" marker-end="url(#arr6)"/>
          <path d="M652 106 L600 106 L600 128" stroke="#087E82" stroke-width="2" fill="none" marker-end="url(#arr6)"/>
          <path d="M185 212 L185 232 L395 232 L395 252" stroke="#087E82" stroke-width="2" fill="none" marker-end="url(#arr6)"/>
          <path d="M600 212 L600 232 L395 232" stroke="#087E82" stroke-width="2" fill="none"/>
          <path d="M395 324 L395 342 L185 342 L185 358" stroke="#087E82" stroke-width="2" fill="none" marker-end="url(#arr6)"/>
          <path d="M360 392 L425 392" stroke="#087E82" stroke-width="2" fill="none" marker-end="url(#arr6)"/>
        </svg>

        <div class="node pale" style="left:10px; top:12px; width:235px; height:72px;">
          <div class="node-title">Load claim</div>
          <div class="node-detail">Read structured record</div>
        </div>
        <div class="node blue" style="left:270px; top:12px; width:235px; height:72px;">
          <div class="node-title">Deterministic checks</div>
          <div class="node-detail">Coverage and estimate</div>
        </div>
        <div class="node pale" style="left:530px; top:12px; width:245px; height:72px;">
          <div class="node-title">Supervisor</div>
          <div class="node-detail">Select specialist work</div>
        </div>

        <div class="node blue" style="left:10px; top:128px; width:350px; height:84px;">
          <div class="node-title">Policy specialist</div>
          <div class="node-detail">Interpret relevant policy excerpts</div>
        </div>
        <div class="node blue" style="left:425px; top:128px; width:350px; height:84px;">
          <div class="node-title">Evidence specialist</div>
          <div class="node-detail">Compare required and present evidence</div>
        </div>

        <div class="node pale" style="left:220px; top:252px; width:350px; height:72px;">
          <div class="node-title">Coordinator</div>
          <div class="node-detail">Recommend review or more information</div>
        </div>

        <div class="node gold" style="left:10px; top:358px; width:350px; height:68px;">
          <div class="node-title">Human review</div>
          <div class="node-detail">Pause and save checkpoint</div>
        </div>
        <div class="node pale" style="left:425px; top:358px; width:350px; height:68px;">
          <div class="node-title">Resume</div>
          <div class="node-detail">Record the reviewer decision</div>
        </div>
      </div>

      <div class="side-panel">
        <h3>Graph controls</h3>
        <div class="panel-item">
          <h4>Shared state</h4>
          <p>Each step reads claim facts and adds its results. Coverage, estimates and specialist findings stay together in the report.</p>
        </div>
        <div class="panel-item">
          <h4>Routing</h4>
          <p>The supervisor sends work to policy and evidence specialists. Both checks are required before the coordinator combines findings.</p>
        </div>
        <div class="panel-item">
          <h4>Checkpoint</h4>
          <p>SQLite saves the paused graph. A reviewer decision resumes the same request so the review can be recorded.</p>
        </div>
      </div>
    </div>
  </div>
  <div class="takeaway">
    <span class="takeaway-tag">KEY POINT</span>
    <span class="takeaway-text">LangGraph runs the checks, gathers specialist findings and pauses for human review. The saved checkpoint lets the reviewer resume the same assessment.</span>
  </div>
  <div class="footer">
    <span>Motor claims  |  Business review</span>
    <span class="page-num">06 / 10</span>
  </div>
</div>

<!-- ==================== SLIDE 7: ROLE BASED WORKFLOW ==================== -->
<div class="slide">
  <div class="top-stripe"></div>
  <div class="header">
    <div>
      <div class="eyebrow">KnowledgeHub  /  Architecture Review</div>
      <div class="title">Role based workflow</div>
      <div class="subtitle">Officers prepare assessments and reviewers record decisions</div>
    </div>
    <div class="header-pill">GOVERNANCE &amp; ROLES</div>
  </div>
  <div class="body-area">
    <div class="grid-with-panel">
      <div class="diagram-box">
        <svg class="arrows" viewBox="0 0 790 440">
          <defs>
            <marker id="arr7" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
              <path d="M0,0 L8,4 L0,8 Z" fill="#087E82"/>
            </marker>
          </defs>
          <path d="M250 76 L270 76" stroke="#087E82" stroke-width="2" fill="none" marker-end="url(#arr7)"/>
          <path d="M510 76 L530 76" stroke="#087E82" stroke-width="2" fill="none" marker-end="url(#arr7)"/>
          <path d="M652 122 L652 150 L130 150 L130 190" stroke="#087E82" stroke-width="2" fill="none" marker-end="url(#arr7)"/>
          <path d="M250 236 L270 236" stroke="#087E82" stroke-width="2" fill="none" marker-end="url(#arr7)"/>
          <path d="M510 236 L530 236" stroke="#087E82" stroke-width="2" fill="none" marker-end="url(#arr7)"/>
          <path d="M652 282 L652 312 L395 312 L395 340" stroke="#087E82" stroke-width="2" fill="none" marker-end="url(#arr7)"/>
        </svg>

        <div class="section-tag" style="left:10px; top:4px;">CLAIMS OFFICER</div>
        <div class="node blue" style="left:10px; top:28px; width:240px; height:94px;">
          <div class="node-title">Select claim</div>
          <div class="node-detail">Dropdown or ID lookup</div>
        </div>
        <div class="node blue" style="left:270px; top:28px; width:240px; height:94px;">
          <div class="node-title">Generate draft</div>
          <div class="node-detail">Review facts and findings</div>
        </div>
        <div class="node blue" style="left:530px; top:28px; width:245px; height:94px;">
          <div class="node-title">Submit</div>
          <div class="node-detail">Move to review queue</div>
        </div>

        <div class="section-tag" style="left:10px; top:166px;">CLAIMS REVIEWER</div>
        <div class="node pale" style="left:10px; top:190px; width:240px; height:94px;">
          <div class="node-title">Open queue</div>
          <div class="node-detail">Select pending report</div>
        </div>
        <div class="node pale" style="left:270px; top:190px; width:240px; height:94px;">
          <div class="node-title">Inspect</div>
          <div class="node-detail">Check rules and sources</div>
        </div>
        <div class="node pale" style="left:530px; top:190px; width:245px; height:94px;">
          <div class="node-title">Decide</div>
          <div class="node-detail">Record outcome and reason</div>
        </div>

        <div class="node gold" style="left:220px; top:340px; width:350px; height:76px;">
          <div class="node-title">Workflow tracking</div>
          <div class="node-detail">Recorded outcome and original findings</div>
        </div>
      </div>

      <div class="side-panel">
        <h3>Access and state</h3>
        <div class="panel-item">
          <h4>Officer</h4>
          <p>Select an available claim, run the checks and inspect the draft. Send it to the review queue when ready.</p>
        </div>
        <div class="panel-item">
          <h4>Reviewer</h4>
          <p>Open a pending report and check its evidence and sources. Approve, override with a reason or request more information.</p>
        </div>
        <div class="panel-item">
          <h4>Shared access</h4>
          <p>Both roles can use knowledge chat and tracking. Completed decisions stay visible in tracking and cannot be changed.</p>
        </div>
      </div>
    </div>
  </div>
  <div class="takeaway">
    <span class="takeaway-tag">KEY POINT</span>
    <span class="takeaway-text">The officer prepares and submits the assessment. The reviewer checks the findings and records a decision. Assessed claims leave the available list, and completed decisions are locked.</span>
  </div>
  <div class="footer">
    <span>Motor claims  |  Business review</span>
    <span class="page-num">07 / 10</span>
  </div>
</div>

<!-- ==================== SLIDE 8: EVALUATION ==================== -->
<div class="slide">
  <div class="top-stripe"></div>
  <div class="header">
    <div>
      <div class="eyebrow">KnowledgeHub  /  Architecture Review</div>
      <div class="title">Evaluation</div>
      <div class="subtitle">How we test tools, search quality, citations, and agent workflows</div>
    </div>
    <div class="header-pill">QUALITY &amp; TESTING</div>
  </div>
  <div class="body-area">
    <div class="grid-with-panel">
      <div class="diagram-box">
        <svg class="arrows" viewBox="0 0 790 440">
          <defs>
            <marker id="arr_eval" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
              <path d="M0,0 L8,4 L0,8 Z" fill="#087E82"/>
            </marker>
          </defs>
          <!-- Data to Tracks -->
          <path d="M223 66 L263 62" stroke="#087E82" stroke-width="1.8" fill="none" marker-end="url(#arr_eval)"/>
          <path d="M223 160 L263 140" stroke="#087E82" stroke-width="1.8" fill="none" marker-end="url(#arr_eval)"/>
          <path d="M223 250 L263 218" stroke="#087E82" stroke-width="1.8" fill="none" marker-end="url(#arr_eval)"/>
          <path d="M223 278 L263 296" stroke="#087E82" stroke-width="1.8" stroke-dasharray="4 3" fill="none" marker-end="url(#arr_eval)"/>
          <path d="M223 364 L263 374" stroke="#087E82" stroke-width="1.8" fill="none" marker-end="url(#arr_eval)"/>
          <!-- Tracks to Outputs -->
          <path d="M565 62 L603 78" stroke="#087E82" stroke-width="1.8" fill="none" marker-end="url(#arr_eval)"/>
          <path d="M565 140 L603 92" stroke="#087E82" stroke-width="1.8" fill="none" marker-end="url(#arr_eval)"/>
          <path d="M565 218 L603 106" stroke="#087E82" stroke-width="1.8" fill="none" marker-end="url(#arr_eval)"/>
          <path d="M565 296 L603 120" stroke="#087E82" stroke-width="1.8" stroke-dasharray="4 3" fill="none" marker-end="url(#arr_eval)"/>
          <path d="M565 374 L603 134" stroke="#087E82" stroke-width="1.8" fill="none" marker-end="url(#arr_eval)"/>
        </svg>

        <div class="section-tag" style="left:8px; top:4px;">1. EVALUATION DATA</div>
        <div class="node white" style="left:8px; top:28px; width:215px; height:84px; padding:10px 13px;">
          <div class="node-title" style="font-size:14px;">Tool test cases</div>
          <div class="node-detail" style="font-size:12px;">10 deterministic cases in <code>tool_test_cases.json</code></div>
        </div>
        <div class="node white" style="left:8px; top:124px; width:215px; height:84px; padding:10px 13px;">
          <div class="node-title" style="font-size:14px;">Retrieval golden set</div>
          <div class="node-detail" style="font-size:12px;">20 questions in <code>retrieval_golden_set.json</code></div>
        </div>
        <div class="node white" style="left:8px; top:220px; width:215px; height:84px; padding:10px 13px;">
          <div class="node-title" style="font-size:14px;">Generation golden set</div>
          <div class="node-detail" style="font-size:12px;">20 questions in <code>generation_golden_set.json</code></div>
        </div>
        <div class="node white" style="left:8px; top:316px; width:215px; height:84px; padding:10px 13px;">
          <div class="node-title" style="font-size:14px;">Agent scenarios</div>
          <div class="node-detail" style="font-size:12px;">8 claim flows in <code>agent_scenarios.json</code></div>
        </div>

        <div class="section-tag" style="left:265px; top:4px;">2. EVALUATION TRACKS (CLI)</div>
        <div class="node blue" style="left:265px; top:28px; width:300px; height:68px; padding:8px 13px;">
          <div class="node-title" style="font-size:14px;">Tools  (<code>evaluate-tools</code>)</div>
          <div class="node-detail" style="font-size:12px;">Checks claim lookup, coverage, estimates &amp; error codes</div>
        </div>
        <div class="node pale" style="left:265px; top:106px; width:300px; height:68px; padding:8px 13px;">
          <div class="node-title" style="font-size:14px;">Retrieval  (<code>evaluate-retrieval</code>)</div>
          <div class="node-detail" style="font-size:12px;">Compares Dense, MMR, BM25 &amp; Hybrid (P@5, R@5, MRR, NDCG)</div>
        </div>
        <div class="node pale" style="left:265px; top:184px; width:300px; height:68px; padding:8px 13px;">
          <div class="node-title" style="font-size:14px;">Generation  (<code>evaluate-generation</code>)</div>
          <div class="node-detail" style="font-size:12px;">Checks citation validity, facts &amp; abstention accuracy</div>
        </div>
        <div class="node white" style="left:265px; top:262px; width:300px; height:68px; padding:8px 13px;">
          <div class="node-title" style="font-size:14px;">RAGAS  (<code>evaluate-ragas</code>, optional)</div>
          <div class="node-detail" style="font-size:12px;">Gemini judge: faithfulness, relevancy &amp; context</div>
        </div>
        <div class="node gold" style="left:265px; top:340px; width:300px; height:68px; padding:8px 13px;">
          <div class="node-title" style="font-size:14px;">Agents  (<code>evaluate-agents</code>)</div>
          <div class="node-detail" style="font-size:12px;">Checks LangGraph routing &amp; required tool calls</div>
        </div>

        <div class="section-tag" style="left:605px; top:4px;">3. VERIFICATION</div>
        <div class="node blue" style="left:605px; top:28px; width:175px; height:120px; padding:10px 13px;">
          <div class="node-title" style="font-size:14px;">CLI JSON output</div>
          <div class="node-detail" style="font-size:12px;">Returns pass/fail counts and metric scores per track</div>
        </div>
        <div class="node pale" style="left:605px; top:166px; width:175px; height:114px; padding:10px 13px;">
          <div class="node-title" style="font-size:14px;">Offline case runner</div>
          <div class="node-detail" style="font-size:12px;"><code>run_case_studies.py</code> verifies 8 claims without a model key</div>
        </div>
        <div class="node gold" style="left:605px; top:298px; width:175px; height:110px; padding:10px 13px;">
          <div class="node-title" style="font-size:14px;">Unit test suite</div>
          <div class="node-detail" style="font-size:12px;"><code>unittest</code> checks API routes, roles, PDFs &amp; review handoff</div>
        </div>
      </div>

      <div class="side-panel">
        <h3>Why we evaluate this way</h3>
        <div class="panel-item">
          <h4>Deterministic first</h4>
          <p>Tool rules, citation checks, and the 8 offline case studies run without model calls so core logic stays predictable.</p>
        </div>
        <div class="panel-item">
          <h4>Search &amp; grounding</h4>
          <p>Golden questions test whether hybrid search finds the right policy and whether answers cite real sources or abstain.</p>
        </div>
        <div class="panel-item">
          <h4>Workflow &amp; judge</h4>
          <p>Agent scenarios verify LangGraph routing and tool calls, while optional RAGAS uses Gemini to score answer faithfulness.</p>
        </div>
      </div>
    </div>
  </div>
  <div class="takeaway">
    <span class="takeaway-tag">KEY POINT</span>
    <span class="takeaway-text">KnowledgeHub separates fast deterministic checks (tools, citations, offline cases) from model-backed runs (retrieval, RAGAS, agent scenarios) so every layer is easy to test and explain.</span>
  </div>
  <div class="footer">
    <span>Motor claims  |  Business review</span>
    <span class="page-num">08 / 10</span>
  </div>
</div>

<!-- ==================== SLIDE 9: USE CASE | CLAIMS OFFICER ==================== -->
<div class="slide">
  <div class="top-stripe"></div>
  <div class="header">
    <div>
      <div class="eyebrow">KnowledgeHub  /  Architecture Review</div>
      <div class="title">Use case | Claims officer</div>
      <div class="subtitle">CLM-1004  •  Front bumper damage after a low speed collision</div>
    </div>
    <div class="header-pill">OFFICER WALKTHROUGH</div>
  </div>
  <div class="body-area">
    <div class="grid-with-panel">
      <div class="diagram-box">
        <svg class="arrows" viewBox="0 0 790 440">
          <defs>
            <marker id="arr8" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
              <path d="M0,0 L8,4 L0,8 Z" fill="#087E82"/>
            </marker>
          </defs>
          <path d="M360 54 L425 54" stroke="#087E82" stroke-width="2" fill="none" marker-end="url(#arr8)"/>
          <path d="M600 96 L600 116 L185 116 L185 138" stroke="#087E82" stroke-width="2" fill="none" marker-end="url(#arr8)"/>
          <path d="M360 180 L425 180" stroke="#087E82" stroke-width="2" fill="none" marker-end="url(#arr8)"/>
          <path d="M600 222 L600 242 L395 242 L395 264" stroke="#087E82" stroke-width="2" fill="none" marker-end="url(#arr8)"/>
        </svg>

        <div class="node blue" style="left:10px; top:12px; width:350px; height:84px;">
          <div class="node-title">1  Select CLM-1004</div>
          <div class="node-detail">Inspect the claim and policy details</div>
        </div>
        <div class="node pale" style="left:425px; top:12px; width:350px; height:84px;">
          <div class="node-title">2  Run assessment</div>
          <div class="node-detail">Apply coverage and estimate rules</div>
        </div>

        <div class="node pale" style="left:10px; top:138px; width:350px; height:84px;">
          <div class="node-title">3  Inspect draft</div>
          <div class="node-detail">Expand evidence, estimate and citations</div>
        </div>
        <div class="node blue" style="left:425px; top:138px; width:350px; height:84px;">
          <div class="node-title">4  Send for review</div>
          <div class="node-detail">Save the request in the review queue</div>
        </div>

        <div class="node gold" style="left:220px; top:264px; width:350px; height:86px;">
          <div class="node-title">Handoff complete</div>
          <div class="node-detail">Claim removed from available dropdown</div>
        </div>

        <div class="node white" style="left:10px; top:374px; width:765px; height:44px; border-left:4px solid #087E82;">
          <div style="font-size:14.5px; font-weight:700; color:#087E82;">Expected result  •  A saved draft awaiting a human decision</div>
        </div>
      </div>

      <div class="side-panel">
        <h3>Case facts</h3>
        <div class="panel-item">
          <h4>Policy</h4>
          <p>POLICY-5004, hatchback, moderate severity. Incident date 18 October 2026.</p>
        </div>
        <div class="panel-item">
          <h4>Coverage</h4>
          <p>The training rule flags potential cover for review. Policy conditions and exclusions still apply.</p>
        </div>
        <div class="panel-item">
          <h4>Evidence</h4>
          <p>The offline case study found no missing mandatory items. Conditional evidence may still be requested.</p>
        </div>
      </div>
    </div>
  </div>
  <div class="takeaway">
    <span class="takeaway-tag">KEY POINT</span>
    <span class="takeaway-text">For CLM-1004, the officer checks the policy, evidence and estimate before submitting the draft. An unsubmitted draft can be reopened, but the claim cannot be assessed again.</span>
  </div>
  <div class="footer">
    <span>Motor claims  |  Business review</span>
    <span class="page-num">09 / 10</span>
  </div>
</div>

<!-- ==================== SLIDE 9: USE CASE | CLAIMS REVIEWER ==================== -->
<div class="slide">
  <div class="top-stripe"></div>
  <div class="header">
    <div>
      <div class="eyebrow">KnowledgeHub  /  Architecture Review</div>
      <div class="title">Use case | Claims reviewer</div>
      <div class="subtitle">Review the CLM-1004 assessment and confirm the recorded outcome</div>
    </div>
    <div class="header-pill">REVIEWER WALKTHROUGH</div>
  </div>
  <div class="body-area">
    <div class="grid-with-panel">
      <div class="diagram-box">
        <svg class="arrows" viewBox="0 0 790 440">
          <defs>
            <marker id="arr9" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto">
              <path d="M0,0 L8,4 L0,8 Z" fill="#087E82"/>
            </marker>
          </defs>
          <path d="M360 54 L425 54" stroke="#087E82" stroke-width="2" fill="none" marker-end="url(#arr9)"/>
          <path d="M600 96 L600 116 L185 116 L185 138" stroke="#087E82" stroke-width="2" fill="none" marker-end="url(#arr9)"/>
          <path d="M360 180 L425 180" stroke="#087E82" stroke-width="2" fill="none" marker-end="url(#arr9)"/>
          <path d="M600 222 L600 242 L395 242 L395 264" stroke="#087E82" stroke-width="2" fill="none" marker-end="url(#arr9)"/>
        </svg>

        <div class="node blue" style="left:10px; top:12px; width:350px; height:84px;">
          <div class="node-title">1  Open review queue</div>
          <div class="node-detail">Select the submitted request</div>
        </div>
        <div class="node pale" style="left:425px; top:12px; width:350px; height:84px;">
          <div class="node-title">2  Inspect findings</div>
          <div class="node-detail">Check policy, evidence and estimate</div>
        </div>

        <div class="node gold" style="left:10px; top:138px; width:350px; height:84px;">
          <div class="node-title">3  Record decision</div>
          <div class="node-detail">Choose approve, override or request information</div>
        </div>
        <div class="node blue" style="left:425px; top:138px; width:350px; height:84px;">
          <div class="node-title">4  Resume graph</div>
          <div class="node-detail">Save the decision and review event</div>
        </div>

        <div class="node pale" style="left:220px; top:264px; width:350px; height:86px;">
          <div class="node-title">5  Check tracking</div>
          <div class="node-detail">Reviewer Approved appears after approval</div>
        </div>

        <div class="node white" style="left:10px; top:374px; width:765px; height:44px; border-left:4px solid #087E82;">
          <div style="font-size:14.5px; font-weight:700; color:#087E82;">Original coverage result remains available in the assessment details.</div>
        </div>
      </div>

      <div class="side-panel">
        <h3>Decision options</h3>
        <div class="panel-item">
          <h4>Approve</h4>
          <p>Accept the preliminary assessment for the review record.</p>
        </div>
        <div class="panel-item">
          <h4>Override</h4>
          <p>Record a different reviewer decision with a required reason.</p>
        </div>
        <div class="panel-item">
          <h4>Request information</h4>
          <p>Mark the assessment as needing information. CLM-1003 provides a missing evidence example.</p>
        </div>
      </div>
    </div>
  </div>
  <div class="takeaway">
    <span class="takeaway-tag">KEY POINT</span>
    <span class="takeaway-text">The reviewer inspects the submitted report and records a decision. Tracking shows the review outcome while keeping the original coverage result in the assessment details.</span>
  </div>
  <div class="footer">
    <span>Motor claims  |  Business review</span>
    <span class="page-num">10 / 10</span>
  </div>
</div>

</body>
</html>
"""

TMP_HTML.write_text(HTML, encoding="utf-8")

browser = CHROME_PATH if Path(CHROME_PATH).exists() else EDGE_PATH
cmd = [
    browser,
    "--headless=new",
    "--disable-gpu",
    "--no-sandbox",
    f"--print-to-pdf={OUT_PDF}",
    "--no-pdf-header-footer",
    TMP_HTML.resolve().as_uri(),
]
subprocess.run(cmd, check=True)
shutil.copy2(OUT_PDF, ROOT_PDF)
print("Generated:", OUT_PDF)
print("Copied to:", ROOT_PDF)

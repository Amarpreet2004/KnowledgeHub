"use strict";

const $ = (selector) => document.querySelector(selector);
const pages = {
  overview: "Overview", officer: "Claims workspace", reviewer: "Review queue",
  chat: "Knowledge chat", tracking: "Workflow tracking",
};
const sampleQuestions = [
  "What evidence and photographs are required for a motor accident claim?",
  "What does the comprehensive motor policy cover?",
  "How do deductibles and depreciation affect a motor claim?",
  "What are the rules for policy cancellation?",
];
const state = {
  page: "overview", role: null, username: null, local: false, ready: false,
  claim: null, assessment: null, submitted: false, reviews: [], selectedReview: null,
  available: [], drafts: [], claimsLoaded: false, claimsError: "",
  records: [], selectedRecord: null, messages: [], session: newSession(), roleVersion: 0, chatBusy: false,
};

function newSession() {
  return globalThis.crypto?.randomUUID?.() || "session-" + Date.now() + "-" + Math.random().toString(36).slice(2);
}
function escapeHtml(value) {
  return String(value ?? "").replace(/[&<>"']/g, (char) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  })[char]);
}
function icon(name, extra = "") {
  return '<svg class="icon ' + extra + '" aria-hidden="true"><use href="#i-' + name + '"/></svg>';
}
function label(value) {
  return String(value ?? "—").replaceAll("_", " ").replace(/\b\w/g, (char) => char.toUpperCase());
}
function dateLabel(value) {
  if (!value) return "—";
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? String(value) : date.toLocaleString(undefined, {dateStyle: "medium", timeStyle: "short"});
}
function money(value) {
  return typeof value === "number" ? new Intl.NumberFormat("en-IN", {style: "currency", currency: "INR", maximumFractionDigits: 2}).format(value) : "—";
}
function allowedPage(page) {
  if (!state.role || !Object.hasOwn(pages, page)) return false;
  if (page === "overview") return true;
  if (state.role === "claims_officer") return ["officer", "chat"].includes(page);
  if (state.role === "claims_reviewer") return ["reviewer", "tracking"].includes(page);
  return false;
}
async function api(path, options = {}) {
  const headers = {"Accept": "application/json", ...options.headers};
  if (options.body !== undefined) headers["Content-Type"] = "application/json";
  let response;
  try {
    response = await fetch(path, {...options, headers, credentials: "same-origin"});
  } catch {
    connection(false, "API disconnected");
    throw new Error("Cannot reach KnowledgeHub. Start Start-KnowledgeHub.cmd, open the address shown in the terminal, then retry.");
  }
  if (state.ready) connection(true, "API connected");
  let data;
  try { data = await response.json(); } catch { data = {}; }
  if (!response.ok) {
    if (response.status === 401 && state.ready && state.local) showLogin();
    const detail = data.detail;
    const error = new Error(typeof detail === "string" ? detail : detail?.message || "Request failed (" + response.status + ")");
    error.status = response.status;
    throw error;
  }
  return data;
}
function toast(message) {
  const element = $("#toast");
  element.textContent = message;
  element.hidden = false;
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => { element.hidden = true; }, 4200);
}
function connection(online, text) {
  const element = $("#connection");
  element.className = "connection " + (online ? "online" : "offline");
  element.innerHTML = "<i></i>" + escapeHtml(text);
}
function resetRoleData() {
  state.roleVersion += 1;
  Object.assign(state, {claim: null, assessment: null, submitted: false, reviews: [],
    selectedReview: null, records: [], selectedRecord: null, messages: [], session: newSession(), chatBusy: false,
    available: [], drafts: [], claimsLoaded: false, claimsError: ""});
}
function updateShell() {
  $("#crumb").textContent = pages[state.page];
  $("#sidebar-tools").hidden = !(state.local && state.role === "claims_reviewer");
  $("#account-name").textContent = state.role === "claims_officer" ? "Claims Officer" : "Claims Reviewer";
  $("#logout").hidden = !state.local;
  document.querySelectorAll("nav [data-page]").forEach((button) => {
    button.hidden = !allowedPage(button.dataset.page);
    button.classList.toggle("active", button.dataset.page === state.page);
    if (button.dataset.page === state.page) button.setAttribute("aria-current", "page");
    else button.removeAttribute("aria-current");
  });
}
function closeMenu() {
  document.body.classList.remove("menu-open");
  $("#menu-button").setAttribute("aria-expanded", "false");
  $("#scrim").hidden = true;
}
function navigate(page) {
  if (!state.ready || !allowedPage(page)) return;
  state.page = page;
  if (location.hash !== "#" + page) history.replaceState(null, "", "#" + page);
  closeMenu();
  updateShell();
  render();
  window.scrollTo({top: 0, behavior: "instant"});
}
function heading(kicker, title, description) {
  return '<div class="page-heading"><div class="eyebrow">' + escapeHtml(kicker) + "</div><h1>" +
    escapeHtml(title) + '</h1><p class="muted">' + escapeHtml(description) + "</p></div>";
}
function pill(value) {
  const warning = /missing|needs|pending|request|not_covered/i.test(value || "");
  return '<span class="pill ' + (warning ? "warn" : "") + '">' + escapeHtml(label(value)) + "</span>";
}
function facts(items, className = "facts") {
  return '<div class="' + className + '">' + items.filter(([, value]) => value !== null && value !== undefined && value !== "")
    .map(([name, value]) => '<div class="' + (className === "metrics" ? "metric" : "fact") +
      '"><small>' + escapeHtml(name) + "</small><strong>" + escapeHtml(value) + "</strong></div>").join("") + "</div>";
}
function notice(text, kind = "") {
  return '<div class="notice ' + kind + '">' + escapeHtml(text) + "</div>";
}
function overview() {
  const reviewerView = state.role === "claims_reviewer";
  const steps = reviewerView ? [
    ["Open review queue", "Select a submitted assessment."],
    ["Record a decision", "Approve, override or request information."],
    ["Track outcome", "Inspect the saved report and decision."],
  ] : [
    ["Load claim", "Inspect policy and incident details."],
    ["Run checks", "Review coverage, evidence and estimate."],
    ["Submit draft", "Send the report for a reviewer decision."],
  ];
  const cards = [
    ["officer", "file", "", "Claims workspace", "Look up a claim, run checks and prepare a draft."],
    ["reviewer", "review", "blue", "Review queue", "Inspect submitted assessments and record decisions."],
    ["chat", "chat", "violet", "Knowledge chat", "Explore policy and procedure sources with citations."],
    ["tracking", "track", "amber", "Workflow tracking", "Follow saved reports and reviewer decisions."],
  ];
  return '<section class="hero"><div class="hero-copy"><div class="eyebrow">Claims operations</div>' +
    '<h1>' + (reviewerView ? "Reviewer overview" : "Officer overview") + '</h1><p>' +
    (reviewerView ? "Review submitted assessments and follow recorded decisions." : "Prepare claim assessments and research policy guidance.") + '</p></div>' +
    $("#hero-art").innerHTML + '</section><div class="section-heading"><div><h2>Explore workspaces</h2>' +
    '<p>Choose a tool to get started.</p></div></div><div class="card-grid">' +
    cards.filter(([page]) => allowedPage(page)).map(([page, symbol, color, title, description]) =>
      '<button class="workspace-card" data-page="' + page + '"><span class="tile-icon ' + color + '">' + icon(symbol) +
      '</span><span class="card-copy"><h3>' + title + "</h3><p>" + description + "</p></span>" +
      icon("arrow", "card-arrow") + "</button>").join("") +
    '</div><div class="section-heading"><div><h2>How a claim moves</h2><p>Every assessment ends at a human review checkpoint.</p></div></div>' +
    '<section class="panel steps">' + steps.map(([title, description], index) => '<div class="step"><span class="step-number">' + (index + 1) +
      "</span><h3>" + title + "</h3><p>" + description + "</p></div>").join("") + "</section>";
}
function sources(citations = []) {
  if (!citations.length) return "";
  return "<details><summary>Source citations (" + citations.length + ")</summary>" + citations.map((source) =>
    '<div class="source"><strong>' + escapeHtml(source.title || source.document_id) +
    "</strong><div>" + escapeHtml(source.document_id) + " · Page " + escapeHtml(source.page || "—") +
    "</div><blockquote>" + escapeHtml(source.quoted_text || source.quote || "") + "</blockquote></div>").join("") + "</details>";
}
function list(items = []) {
  return items.length ? items.map((item) => escapeHtml(label(item))).join(", ") : "None recorded";
}
function assessmentView(report = {}, requestId = "", record = null) {
  const coverage = report.coverage || {}, evidence = report.evidence_facts || {}, estimate = report.estimate;
  const final = ["reviewer_approved", "reviewer_overridden", "needs_information"].includes(record?.status);
  const specialists = [["Policy specialist", report.policy_finding], ["Evidence specialist", report.evidence_finding]];
  return '<section class="panel"><div class="toolbar"><h2>Assessment summary</h2>' +
    (final ? pill(record.status) : report.workflow_status ? pill(report.workflow_status) : "") + "</div>" +
    (requestId ? '<p class="muted">Request ' + escapeHtml(requestId) + "</p>" : "") +
    (final
      ? facts([["Review outcome", label(record.status)], ["Review status", "Decision recorded"]], "metrics") +
        "<p>Human review has been recorded. The coverage rule result below is the original assessment.</p>" +
        (record.review_events || []).filter(event => event.reason).map(event => notice("Review reason · " + event.reason)).join("")
      : facts([["Next action", label(report.recommended_next_action)], ["Coverage at assessment", label(coverage.coverage_result)]], "metrics") +
        "<p>" + escapeHtml(report.rationale || "") + "</p>") +
    '<details' + (final ? "" : " open") + '><summary>' + (final ? "Original coverage assessment" : "Coverage assessment") +
    '</summary><p>' + escapeHtml(coverage.explanation || "No explanation recorded.") +
    "</p>" + facts([["Original rule result", label(coverage.coverage_result)],
      ["Policy active on incident date", coverage.policy_active_on_date ? "Yes" : "No"],
      ["Rules", (coverage.rule_ids || []).join(", ") || "None"]]) + "</details>" +
    '<details><summary>Evidence checklist</summary><p>Required: ' + list(evidence.required) +
    "</p><p>Present: " + list(evidence.present) + "</p><p>Missing: " + list(evidence.missing) + "</p></details>" +
    (estimate ? '<details><summary>Indicative repair estimate</summary>' +
      facts([["Parts", money(estimate.parts_cost_inr)], ["Labour", money(estimate.labour_cost_inr)],
        ["Severity adjustment", money(estimate.severity_adjustment_inr)], ["Tax", money(estimate.tax_inr)],
        ["Total", money(estimate.total_estimate_inr)]]) + "<p>" + escapeHtml(estimate.disclaimer) + "</p></details>" :
      notice("No estimate is available for this scenario.", "warn")) +
    specialists.filter(([, finding]) => finding).map(([title, finding]) =>
      "<details><summary>" + title + "</summary>" + pill(finding.status) + "<p>" + escapeHtml(finding.summary) +
      "</p>" + (finding.findings || []).map((item) => "<p>• " + escapeHtml(item) + "</p>").join("") +
      sources(finding.citations) + "</details>").join("") + "</section>";
}
function officer() {
  const claim = state.claim;
  const claimCards = [
    ...state.available.map(item => ({...item, kind: "claim"})),
    ...state.drafts.map(item => ({...item, kind: "draft"})),
  ];
  return heading("Officer workspace", "Claim assessment", "Load a claim, inspect the findings and submit a draft for review.") +
    '<section class="panel"><h2>Find a claim</h2><form id="lookup-form" class="field-row">' +
    '<div class="field"><label for="claim-id">Claim ID</label><input id="claim-id" name="claim" placeholder="CLM-1004" required value="' +
    escapeHtml(claim?.claim_id || "") + '"></div><button class="button primary" type="submit">Load claim</button></form>' +
    '</section><section class="panel mailbox"><div class="toolbar"><div><h2>Claim mailbox</h2>' +
    '<p class="muted">Select a card to open a claim or continue a saved draft.</p></div>' +
    '<div class="actions">' + (state.claimsLoaded ? '<span class="pill">' + claimCards.length + ' available</span>' : "") +
    '<button class="button small" type="button" data-action="refresh-claims">Refresh</button></div></div>' +
    (state.claimsError ? notice(state.claimsError + " Use Refresh to try again.", "warn") : "") +
    (!state.claimsLoaded ? (state.claimsError ? "" : notice("Loading claims…")) : claimCards.length ?
      '<div class="mailbox-grid">' + claimCards.map(item => {
        const draft = item.kind === "draft";
        const selected = claim?.claim_id === item.claim_id;
        return '<button type="button" class="mailbox-card ' + (selected ? "selected" : "") + '" ' +
          (draft ? 'data-draft="' : 'data-claim="') + escapeHtml(item.claim_id) + '"' +
          (selected ? ' aria-current="true"' : "") + '><span class="mailbox-card-top">' +
          '<span class="tile-icon">' + icon("file") + '</span><span class="pill ' + (draft ? "warn" : "") + '">' +
          (draft ? "Draft ready" : "New claim") + '</span></span><strong>' + escapeHtml(item.claim_id) + '</strong>' +
          '<span class="mailbox-meta">' + (draft ? "Continue assessment" :
            escapeHtml((item.policy_number || "") + " · " + label(item.damage_type))) + '</span>' +
          '<span class="mailbox-open">' + (draft ? "Open draft" : "Open claim") + icon("arrow") + '</span></button>';
      }).join("") + '</div>' : notice("No claims or drafts are available in your mailbox.")) + "</section>" +
    (claim ? '<section class="panel" id="claim-details"><div class="toolbar"><h2 tabindex="-1" id="claim-details-title">' + escapeHtml(claim.claim_id) + "</h2>" +
      pill(claim.claim_status) + "</div>" + facts([["Policy", claim.policy_number], ["Incident date", claim.incident_date],
        ["Vehicle", claim.vehicle_type], ["Damage", label(claim.damage_type)], ["Severity", label(claim.severity)]]) +
      "<p>" + escapeHtml(claim.reported_description) + '</p><div class="actions" style="margin-top:15px">' +
      '<button class="button primary" data-action="assess" ' + (state.assessment ? "disabled" : "") + '>Run assessment</button>' +
      '<button class="button" data-action="submit-review" ' + (!state.assessment || state.submitted ? "disabled" : "") +
      ">Send for review</button></div></section>" : "") +
    (state.assessment ? (state.submitted ? notice("Submitted to the reviewer queue.") : "") +
      assessmentView(state.assessment.assessment, state.assessment.request_id) : "");
}
function recordList(records, selected, action) {
  return '<div class="record-list">' + records.map((item) =>
    '<button class="record ' + (item.request_id === selected ? "selected" : "") + '" data-action="' + action +
    '" data-id="' + escapeHtml(item.request_id) + '"><span><strong>' + escapeHtml(item.claim_id) +
    "</strong><small>" + escapeHtml(dateLabel(item.created_at)) + "</small></span>" + pill(item.status) + "</button>").join("") + "</div>";
}
function reviewer() {
  const selected = state.reviews.find((item) => item.request_id === state.selectedReview);
  return heading("Reviewer workspace", "Review queue", "Inspect submitted reports and record a human decision.") +
    '<section class="panel"><div class="toolbar"><h2>Pending assessments</h2><button class="button small" data-action="refresh-reviews">Refresh</button></div>' +
    (state.reviews.length ? recordList(state.reviews, state.selectedReview, "select-review") :
      notice("No assessments are waiting for review.")) + "</section>" +
    (selected ? assessmentView(selected.assessment, selected.request_id) +
      '<section class="panel"><h2>Record a decision</h2><form id="decision-form"><div class="field"><label for="decision">Decision</label>' +
      '<select id="decision" name="decision"><option value="request_more_information">Request more information</option>' +
      '<option value="approve">Approve assessment</option><option value="override">Override assessment</option></select></div>' +
      '<div class="field" style="margin:12px 0"><label for="reason">Reason (required for override)</label>' +
      '<textarea id="reason" name="reason"></textarea></div><button class="button primary">Record decision</button></form></section>' : "");
}
function tracking() {
  const selected = state.records.find((item) => item.request_id === state.selectedRecord);
  const report = selected?.assessment || {};
  const stages = [["Claim lookup", "claim"], ["Coverage and estimate", "coverage"], ["Supervisor", "supervisor_decision"],
    ["Policy specialist", "policy_finding"], ["Evidence specialist", "evidence_finding"], ["Coordinator", "workflow_status"]];
  return heading("Assessment history", "Workflow tracking", "Inspect saved assessment stages and reviewer decisions.") +
    '<section class="panel"><div class="toolbar"><h2>Saved reports</h2><button class="button small" data-action="refresh-tracking">Refresh</button></div>' +
    (state.records.length ? recordList(state.records, state.selectedRecord, "select-record") : notice("No saved reports yet.")) + "</section>" +
    (selected ? '<section class="panel"><h2>Workflow stages</h2><div class="timeline">' +
      stages.map(([title, key]) => '<div class="timeline-item"><span class="timeline-dot">' + (report[key] ? "✓" : "–") +
        "</span><div><strong>" + title + "</strong><div class=\"muted\">" + (report[key] ? "Recorded" : "Not recorded") + "</div></div></div>").join("") +
      '<div class="timeline-item"><span class="timeline-dot">' +
      ((selected.review_events || []).length ? "✓" : "–") + '</span><div><strong>Human review</strong><div class="muted">' +
      escapeHtml(label(selected.status)) + "</div></div></div></div>" +
      (selected.review_events || []).map((event) => notice(label(event.decision) + " · " + dateLabel(event.created_at) +
      (event.reason ? " · " + event.reason : ""))).join("") + "</section>" + assessmentView(report, selected.request_id, selected) : "");
}
function chat() {
  return heading("Source research", "Knowledge chat", "Ask about policy and procedure documents available to your role.") +
    '<div class="chat-layout"><section class="panel"><div class="toolbar"><h2>Conversation</h2>' +
    '<button class="button small" data-action="clear-chat" ' + (state.chatBusy ? "disabled" : "") + '>Clear chat</button></div>' +
    (state.messages.length ? '<div class="messages">' + state.messages.map((message) =>
      '<div class="message ' + message.role + '"><div class="speaker">' + (message.role === "user" ? "You" : "Knowledge assistant") +
      "</div>" + (message.notice ? notice(message.notice, "warn") : "") +
      escapeHtml(message.content) + sources(message.citations) + "</div>").join("") + "</div>" :
      notice("Ask a question about a policy, procedure or historical claim. Historical cases are examples.")) +
    '<div class="sample-questions"><p class="muted">Try a sample question</p><div class="quick-cases">' +
    sampleQuestions.map((question, index) => '<button class="button small" data-sample="' + index + '" ' +
      (state.chatBusy ? "disabled" : "") + '>' + escapeHtml(question) + '</button>').join("") + '</div></div>' +
    '<form id="chat-form" class="field"><label for="question">Your question</label><textarea id="question" name="question" maxlength="2000" required placeholder="What evidence is required for a motor claim?"></textarea>' +
    '<small class="muted">Enter to send · Shift+Enter for a new line</small>' +
    '<button class="button primary" type="submit" ' + (state.chatBusy ? "disabled" : "") + '>' +
    (state.chatBusy ? "Searching sources…" : "Ask question") + '</button></form></section></div>';
}
function render() {
  $("#content").innerHTML = ({overview, officer, reviewer, chat, tracking}[state.page])();
}
let claimsFetch = 0;
let claimSelection = 0;
async function refreshClaims() {
  const version = state.roleVersion, fetchId = ++claimsFetch;
  try {
    const [available, drafts] = await Promise.all([api("/claims/available"), api("/claims/drafts")]);
    if (version !== state.roleVersion || fetchId !== claimsFetch) return;
    Object.assign(state, {available, drafts, claimsLoaded: true, claimsError: ""});
    if (state.page === "officer") render();
  } catch (error) {
    if (version !== state.roleVersion || fetchId !== claimsFetch) return;
    state.claimsError = error.message || "Could not load the claim mailbox.";
    if (state.page === "officer") render();
  }
}
async function loadDraft(id) {
  const version = state.roleVersion, selection = ++claimSelection;
  const result = await api("/claims/" + encodeURIComponent(id) + "/draft");
  if (version !== state.roleVersion || selection !== claimSelection) return;
  Object.assign(state, {claim: result.claim, assessment: result.draft, submitted: false});
  if (state.page === "officer") { render(); showClaimDetails(); }
}
function showClaimDetails() {
  const title = $("#claim-details-title");
  if (!title) return;
  title.focus({preventScroll: true});
  title.scrollIntoView({block: "start", behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "instant" : "smooth"});
}
async function refreshReviews() {
  const version = state.roleVersion;
  const reviews = await api("/reviews/pending");
  if (version !== state.roleVersion) return;
  state.reviews = reviews;
  if (!state.reviews.some((item) => item.request_id === state.selectedReview)) state.selectedReview = state.reviews[0]?.request_id || null;
  if (state.page === "reviewer") render();
}
async function refreshTracking() {
  const version = state.roleVersion;
  const records = await api("/workflow/tracking");
  if (version !== state.roleVersion) return;
  state.records = records;
  if (!state.records.some((item) => item.request_id === state.selectedRecord)) state.selectedRecord = state.records[0]?.request_id || null;
  if (state.page === "tracking") render();
}
async function loadClaim(id) {
  const version = state.roleVersion, selection = ++claimSelection;
  let claim;
  const claimPath = "/claims/" + encodeURIComponent(id.trim().toUpperCase());
  try {
    claim = await api(claimPath);
  } catch (error) {
    if (error.status === 409) {
      try {
        const result = await api(claimPath + "/draft");
        if (version !== state.roleVersion || selection !== claimSelection) return;
        Object.assign(state, {claim: result.claim, assessment: result.draft, submitted: false});
        if (state.page === "officer") { render(); showClaimDetails(); }
        return;
      } catch (draftError) {
        if (draftError.status !== 409) throw draftError;
        await refreshClaims();
      }
    }
    throw error;
  }
  if (version !== state.roleVersion || selection !== claimSelection) return;
  Object.assign(state, {claim, assessment: null, submitted: false});
  if (state.page === "officer") { render(); showClaimDetails(); }
}
async function runAction(action, id) {
  const version = state.roleVersion;
  if (action === "assess") {
    const claimId = state.claim.claim_id;
    const assessment = await api("/claims/" + encodeURIComponent(claimId) + "/assessment", {method: "POST"});
    if (version !== state.roleVersion || state.claim?.claim_id !== claimId) return;
    state.assessment = assessment;
    state.submitted = false;
    toast("Assessment generated.");
    await refreshClaims();
  } else if (action === "submit-review") {
    const request = state.assessment.request_id;
    await api("/claims/" + encodeURIComponent(state.claim.claim_id) + "/assessment/" + encodeURIComponent(request) + "/send-for-review", {method: "POST"});
    if (version !== state.roleVersion) return;
    state.submitted = true; toast("Sent to the review queue.");
    await refreshClaims();
  } else if (action === "refresh-claims") { await refreshClaims(); return; }
  else if (action === "refresh-reviews") { await refreshReviews(); return; }
  else if (action === "select-review") state.selectedReview = id;
  else if (action === "refresh-tracking") { await refreshTracking(); return; }
  else if (action === "select-record") state.selectedRecord = id;
  else if (action === "clear-chat") {
    let cleared = true;
    try {
      await api("/chat/clear", {method: "POST", body: JSON.stringify({session_id: state.session})});
    } catch (error) {
      cleared = false;
      toast("Server chat could not be cleared: " + error.message);
    }
    if (version !== state.roleVersion) return;
    state.messages = []; state.session = newSession();
    if (cleared) toast("Chat cleared.");
  }
  render();
}
async function busy(button, task) {
  const original = button?.innerHTML;
  if (button) { button.disabled = true; button.textContent = "Working…"; }
  try { await task(); }
  catch (error) { toast(error.message || "Request failed."); }
  finally { if (button?.isConnected) { button.disabled = false; button.innerHTML = original; } }
}
document.addEventListener("click", (event) => {
  const button = event.target.closest("[data-page], [data-claim], [data-draft], [data-action], [data-sample]");
  if (!button) return;
  event.preventDefault();
  if (button.dataset.sample !== undefined) {
    const question = $("#question");
    if (question) { question.value = sampleQuestions[Number(button.dataset.sample)]; question.focus(); }
  } else if (button.dataset.page) {
    navigate(button.dataset.page);
    if (state.page === "officer") busy(null, refreshClaims);
    if (state.page === "reviewer") busy(null, refreshReviews);
    if (state.page === "tracking") busy(null, refreshTracking);
  } else if (button.dataset.draft) busy(button, () => loadDraft(button.dataset.draft));
  else if (button.dataset.claim) busy(button, () => loadClaim(button.dataset.claim));
  else busy(button, () => runAction(button.dataset.action, button.dataset.id));
});
document.addEventListener("submit", (event) => {
  const form = event.target;
  if (!["lookup-form", "decision-form", "chat-form"].includes(form.id)) return;
  event.preventDefault();
  const fields = new FormData(form);
  busy(form.querySelector("button[type=submit], button:not([type])"), async () => {
    if (form.id === "lookup-form") await loadClaim(String(fields.get("claim")));
    if (form.id === "decision-form") {
      const decision = fields.get("decision"), reason = String(fields.get("reason") || "").trim();
      if (decision === "override" && !reason) throw new Error("Enter a reason for the override.");
      await api("/reviews/" + encodeURIComponent(state.selectedReview) + "/decision",
        {method: "POST", body: JSON.stringify({decision, reason: reason || null})});
      toast("Decision recorded."); await refreshReviews();
    }
    if (form.id === "chat-form") {
      const question = String(fields.get("question") || "").trim();
      if (!question || state.chatBusy) return;
      const version = state.roleVersion;
      state.chatBusy = true;
      state.messages.push({role: "user", content: question});
      render();
      try {
        const response = await api("/chat", {method: "POST", body: JSON.stringify({session_id: state.session, question})});
        if (version !== state.roleVersion) return;
        state.messages.push({role: "assistant", content: (response.abstained ? "Insufficient supporting evidence.\n" : "") + response.answer,
          citations: response.citations, notice: response.notice});
      } catch (error) {
        if (version !== state.roleVersion) return;
        state.messages.push({role: "assistant", content: "Request failed: " + error.message});
      }
      state.chatBusy = false;
      if (state.page === "chat") render();
    }
  });
});
$("#menu-button").addEventListener("click", () => {
  document.body.classList.add("menu-open"); $("#scrim").hidden = false;
  $("#menu-button").setAttribute("aria-expanded", "true");
});
$("#scrim").addEventListener("click", closeMenu);
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape") closeMenu();
  if (event.target.id !== "question" || event.key !== "Enter" || event.shiftKey || event.isComposing) return;
  event.preventDefault();
  if (!state.chatBusy && !event.repeat) event.target.form?.requestSubmit();
});
window.addEventListener("hashchange", () => {
  const page = location.hash.slice(1);
  if (allowedPage(page)) {
    navigate(page);
    if (state.page === "officer") busy(null, refreshClaims);
    if (state.page === "reviewer") busy(null, refreshReviews);
    if (state.page === "tracking") busy(null, refreshTracking);
  }
});
$("#reset-open").addEventListener("click", () => {
  $("#reset-confirm").value = "";
  $("#reset-error").textContent = "";
  $("#reset-submit").disabled = true;
  $("#reset-dialog").showModal();
  $("#reset-confirm").focus();
});
$("#reset-confirm").addEventListener("input", (event) => {
  $("#reset-submit").disabled = event.target.value !== "RESET";
});
$("#reset-cancel").addEventListener("click", () => $("#reset-dialog").close());
$("#reset-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  if ($("#reset-confirm").value !== "RESET") return;
  $("#reset-submit").disabled = true;
  $("#reset-cancel").disabled = true;
  try {
    await api("/workspace/reset", {method: "POST", body: JSON.stringify({confirmation: "RESET"})});
    resetRoleData();
    $("#reset-dialog").close();
    navigate("overview");
    toast("Workflow database reset. Claims are available again.");
  } catch (error) {
    $("#reset-error").textContent = error.message;
  } finally {
    $("#reset-cancel").disabled = false;
    $("#reset-submit").disabled = $("#reset-confirm").value !== "RESET";
  }
});
function showLogin(message = "") {
  state.ready = false;
  state.role = null;
  state.username = null;
  resetRoleData();
  closeMenu();
  if ($("#reset-dialog").open) $("#reset-dialog").close();
  $(".app-shell").hidden = true;
  $("#login-screen").hidden = false;
  $("#login-status").hidden = true;
  $("#login-form").hidden = false;
  $("#demo-accounts").hidden = false;
  $("#login-password").value = "";
  $("#login-error").textContent = message;
  $("#login-error").hidden = !message;
}
$("#login-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const button = event.target.querySelector("button[type=submit]");
  button.disabled = true;
  $("#login-error").hidden = true;
  try {
    await api("/auth/login", {method: "POST",
      body: JSON.stringify({username: $("#login-username").value, password: $("#login-password").value})});
    $("#login-password").value = "";
    history.replaceState(null, "", "#overview");
    await start();
  } catch (error) {
    $("#login-error").textContent = error.message;
    $("#login-error").hidden = false;
  } finally {
    button.disabled = false;
  }
});
$("#logout").addEventListener("click", async () => {
  $("#logout").disabled = true;
  try {
    await api("/auth/logout", {method: "POST"});
    history.replaceState(null, "", "#overview");
    showLogin();
    $("#login-username").value = "";
    $("#login-username").focus();
  } catch (error) {
    toast("Could not sign out. " + error.message);
  } finally {
    $("#logout").disabled = false;
  }
});
async function start() {
  $("#connection-retry").hidden = true;
  try {
    const context = await api("/workspace/context");
    if (context.revision !== 5) {
      throw new Error("An older KnowledgeHub server is running. Start the project with Start-KnowledgeHub.cmd and open the address it prints.");
    }
    resetRoleData();
    state.local = context.local; state.role = context.role; state.username = context.username; state.ready = true;
    $("#login-screen").hidden = true;
    $(".app-shell").hidden = false;
    connection(true, "API connected");
    const page = location.hash.slice(1);
    navigate(allowedPage(page) ? page : "overview");
    if (state.page === "officer") busy(null, refreshClaims);
    if (state.page === "reviewer") busy(null, refreshReviews);
    if (state.page === "tracking") busy(null, refreshTracking);
  } catch (error) {
    if (error.status === 401) { showLogin(); return; }
    $("#login-status").hidden = false;
    $("#login-status").textContent = "Workspace unavailable. " + error.message;
    $("#connection-retry").hidden = false;
  }
}
$("#connection-retry").addEventListener("click", start);
start();

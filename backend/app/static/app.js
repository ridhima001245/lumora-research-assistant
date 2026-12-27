// LUMORA Frontend Logic
const API = "/api";

let currentProjectId = null;
let currentDraft = null;
let activeDraftSection = "abstract";
let currentChatSessionId = null;

// Initialize on page load
document.addEventListener("DOMContentLoaded", async () => {
  if (window.lucide) lucide.createIcons();
  await checkSystemStatus();
  await loadProjects();
  setupEventListeners();
});

function setupEventListeners() {
  // Project switch
  document.getElementById("project-select").addEventListener("change", (e) => {
    currentProjectId = parseInt(e.target.value);
    onProjectChange();
  });

  // Seed sample
  document.getElementById("btn-seed-sample").addEventListener("click", seedSampleData);

  // New project modal
  document.getElementById("btn-new-project").addEventListener("click", () => {
    openModal("modal-project");
  });

  document.getElementById("new-project-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const name = document.getElementById("new-proj-name").value;
    const desc = document.getElementById("new-proj-desc").value;
    try {
      const res = await fetch(`${API}/projects`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name, description: desc })
      });
      const data = await res.json();
      closeModal("modal-project");
      document.getElementById("new-project-form").reset();
      await loadProjects();
      document.getElementById("project-select").value = data.id;
      currentProjectId = data.id;
      onProjectChange();
    } catch (err) {
      alert("Failed to create project: " + err.message);
    }
  });

  // Upload Paper Form
  document.getElementById("upload-paper-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    if (!currentProjectId) {
      alert("Please select or create a project first.");
      return;
    }
    const fileInput = document.getElementById("pdf-file-input");
    if (!fileInput.files.length) return;

    const formData = new FormData();
    formData.append("project_id", currentProjectId);
    formData.append("file", fileInput.files[0]);

    const title = document.getElementById("paper-title-input").value;
    const authors = document.getElementById("paper-authors-input").value;
    const year = document.getElementById("paper-year-input").value;
    if (title) formData.append("title", title);
    if (authors) formData.append("authors", authors);
    if (year) formData.append("year", year);

    const submitBtn = document.getElementById("btn-submit-paper");
    const origText = submitBtn.innerHTML;
    submitBtn.innerHTML = `<span class="animate-spin inline-block mr-1">⌛</span> Parsing & Indexing PDF...`;
    submitBtn.disabled = true;

    try {
      const res = await fetch(`${API}/papers/upload`, {
        method: "POST",
        body: formData
      });
      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || "Upload failed");
      }
      document.getElementById("upload-paper-form").reset();
      await loadPapers();
      await checkSystemStatus();
      alert("Paper successfully parsed, segmented, and indexed into vector store!");
    } catch (err) {
      alert("Upload error: " + err.message);
    } finally {
      submitBtn.innerHTML = origText;
      submitBtn.disabled = false;
      if (window.lucide) lucide.createIcons();
    }
  });

  // Chat Form
  document.getElementById("chat-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const input = document.getElementById("chat-input");
    const query = input.value.trim();
    if (!query) return;
    input.value = "";
    await sendQuery(query);
  });

  // Literature Review Generation
  document.getElementById("btn-generate-review").addEventListener("click", generateLiteratureReview);

  // Copy Review
  document.getElementById("btn-copy-review").addEventListener("click", () => {
    const text = document.getElementById("review-markdown-view").innerText;
    navigator.clipboard.writeText(text);
    alert("Review markdown copied to clipboard!");
  });

  // Gap Analysis
  document.getElementById("btn-analyze-gaps").addEventListener("click", analyzeGaps);

  // Paper Assistant Generation
  document.getElementById("btn-generate-draft").addEventListener("click", generatePaperDraft);
  document.getElementById("btn-save-draft").addEventListener("click", saveDraftSection);
  document.getElementById("btn-export-latex").addEventListener("click", exportLatex);
  document.getElementById("btn-export-bibtex").addEventListener("click", exportBibtex);
}

// System status check
async function checkSystemStatus() {
  try {
    const res = await fetch(`${API}/system/status`);
    const data = await res.json();
    document.getElementById("status-db").innerText = `${data.database.type} (Connected)`;
    document.getElementById("status-vector").innerText = `${data.vector_store.type}`;
    document.getElementById("status-llm").innerText = data.llm_engine.active_provider;
    document.getElementById("stat-papers").innerText = data.database.total_papers;
    document.getElementById("stat-chunks").innerText = data.database.total_chunks_indexed;
    document.getElementById("stat-gaps").innerText = data.database.total_gaps_identified;
  } catch (err) {
    console.error("System status check failed", err);
  }
}

// Load projects list
async function loadProjects() {
  try {
    const res = await fetch(`${API}/projects`);
    const projects = await res.json();
    const select = document.getElementById("project-select");
    select.innerHTML = "";

    if (!projects.length) {
      // Auto-create or offer seed
      select.innerHTML = `<option value="">No projects found (Click Seed)</option>`;
      return;
    }

    projects.forEach(p => {
      const opt = document.createElement("option");
      opt.value = p.id;
      opt.innerText = `${p.name} (${p.paper_count} papers)`;
      select.appendChild(opt);
    });

    if (!currentProjectId || !projects.some(p => p.id === currentProjectId)) {
      currentProjectId = projects[0].id;
    }
    select.value = currentProjectId;
    onProjectChange();
  } catch (err) {
    console.error("Failed to load projects", err);
  }
}

async function onProjectChange() {
  if (!currentProjectId) return;
  await loadPapers();
  await loadReviews();
  await loadGaps();
  await loadDrafts();
  currentChatSessionId = null;
  resetChatMessages();
}

// Seed sample benchmark papers
async function seedSampleData() {
  const btn = document.getElementById("btn-seed-sample");
  const orig = btn.innerHTML;
  btn.innerHTML = `<span class="animate-spin inline-block mr-1">⌛</span> Seeding benchmark papers...`;
  btn.disabled = true;
  try {
    const res = await fetch(`${API}/projects/seed-sample`, { method: "POST" });
    const data = await res.json();
    await loadProjects();
    document.getElementById("project-select").value = data.project_id;
    currentProjectId = data.project_id;
    await onProjectChange();
    await checkSystemStatus();
    alert(`Benchmark corpus ready! 5 peer-reviewed papers indexed with full sections.`);
  } catch (err) {
    alert("Seeding error: " + err.message);
  } finally {
    btn.innerHTML = orig;
    btn.disabled = false;
    if (window.lucide) lucide.createIcons();
  }
}

// Load papers in current project
async function loadPapers() {
  if (!currentProjectId) return;
  try {
    const res = await fetch(`${API}/papers?project_id=${currentProjectId}`);
    const papers = await res.json();
    const container = document.getElementById("papers-list-container");
    const badge = document.getElementById("papers-count-badge");
    badge.innerText = `${papers.length} paper${papers.length === 1 ? '' : 's'}`;

    if (!papers.length) {
      container.innerHTML = `
        <div class="text-center py-12 text-slate-400 text-xs">
          <i data-lucide="book-copy" class="w-10 h-10 mx-auto mb-2 opacity-50"></i>
          No papers indexed in this project yet.<br>Click "Seed Benchmark Papers" above or upload a PDF to begin.
        </div>
      `;
      if (window.lucide) lucide.createIcons();
      return;
    }

    container.innerHTML = "";
    papers.forEach(p => {
      const card = document.createElement("div");
      card.className = "p-4 rounded-xl border border-slate-200 bg-slate-50/50 hover:bg-white hover:border-indigo-300 transition space-y-2";
      
      const secBadges = (p.sections || []).map(s => 
        `<span class="px-2 py-0.5 rounded text-[10px] font-medium bg-indigo-50 text-indigo-700 border border-indigo-100">${s.section_type}</span>`
      ).join(" ");

      card.innerHTML = `
        <div class="flex justify-between items-start gap-2">
          <div class="space-y-1">
            <h4 class="font-semibold text-xs text-slate-900 leading-snug">${p.title}</h4>
            <p class="text-[11px] text-slate-500 font-medium">${p.authors} (${p.publication_year || '2026'}) • <span class="font-mono text-slate-400">${p.doi || 'Indexed'}</span></p>
          </div>
          <button onclick="deletePaper(${p.id})" class="text-slate-400 hover:text-red-600 p-1 rounded" title="Delete paper">
            <i data-lucide="trash-2" class="w-3.5 h-3.5"></i>
          </button>
        </div>
        <p class="text-[11px] text-slate-600 line-clamp-2">${p.abstract || 'No abstract text available'}</p>
        <div class="flex flex-wrap items-center gap-1.5 pt-1">
          <span class="text-[10px] text-slate-400 font-semibold mr-1">Sections:</span>
          ${secBadges || '<span class="text-[10px] text-slate-400">General</span>'}
        </div>
      `;
      container.appendChild(card);
    });
    if (window.lucide) lucide.createIcons();
  } catch (err) {
    console.error("Failed to load papers", err);
  }
}

async function deletePaper(paperId) {
  if (!confirm("Are you sure you want to remove this paper and all its indexed chunks?")) return;
  try {
    await fetch(`${API}/papers/${paperId}`, { method: "DELETE" });
    await loadPapers();
    await checkSystemStatus();
  } catch (err) {
    alert("Delete failed: " + err.message);
  }
}

// TAB NAVIGATION
function switchTab(tabName) {
  document.querySelectorAll(".tab-content").forEach(el => el.classList.add("hidden"));
  document.querySelectorAll(".tab-btn").forEach(el => {
    el.classList.remove("active", "border-indigo-600", "text-indigo-600");
    el.classList.add("border-transparent", "text-slate-500");
  });

  const activeContent = document.getElementById(`tab-${tabName}`);
  const activeBtn = document.getElementById(`tab-btn-${tabName}`);
  if (activeContent) activeContent.classList.remove("hidden");
  if (activeBtn) {
    activeBtn.classList.add("active", "border-indigo-600", "text-indigo-600");
    activeBtn.classList.remove("border-transparent", "text-slate-500");
  }
  if (window.lucide) lucide.createIcons();
}

// COMPANION / RAG
function resetChatMessages() {
  const container = document.getElementById("chat-messages-container");
  container.innerHTML = `
    <div class="flex items-start space-x-3">
      <div class="w-8 h-8 rounded-lg bg-indigo-600 flex items-center justify-center text-white flex-shrink-0">
        <i data-lucide="bot" class="w-4 h-4"></i>
      </div>
      <div class="bg-slate-100 p-4 rounded-2xl rounded-tl-none max-w-2xl text-xs space-y-2 text-slate-800">
        <p class="font-semibold text-slate-900">Hello! I am LUMORA, your AI Research Companion.</p>
        <p>I assist you in querying research literature, understanding complex academic concepts, and retrieving verifiable evidence across your indexed papers. Type a query below or select a preset to explore.</p>
      </div>
    </div>
  `;
  if (window.lucide) lucide.createIcons();
}

function sendPresetQuery(text) {
  switchTab("companion");
  document.getElementById("chat-input").value = text;
  sendQuery(text);
}

async function sendQuery(query) {
  if (!currentProjectId) {
    alert("Please select a project first.");
    return;
  }

  const container = document.getElementById("chat-messages-container");

  // Append user bubble
  const userBubble = document.createElement("div");
  userBubble.className = "flex justify-end";
  userBubble.innerHTML = `
    <div class="bg-indigo-600 text-white p-3.5 rounded-2xl rounded-tr-none max-w-xl text-xs shadow-sm">
      ${escapeHtml(query)}
    </div>
  `;
  container.appendChild(userBubble);

  // Append thinking bubble
  const thinkBubble = document.createElement("div");
  thinkBubble.className = "flex items-start space-x-3";
  thinkBubble.id = "thinking-bubble";
  thinkBubble.innerHTML = `
    <div class="w-8 h-8 rounded-lg bg-indigo-600 flex items-center justify-center text-white flex-shrink-0">
      <i data-lucide="bot" class="w-4 h-4"></i>
    </div>
    <div class="bg-slate-100 p-3.5 rounded-2xl rounded-tl-none max-w-2xl text-xs text-slate-500 italic flex items-center space-x-2">
      <span class="animate-spin inline-block">⏳</span>
      <span>Retrieving dense vector chunks & synthesizing academic response...</span>
    </div>
  `;
  container.appendChild(thinkBubble);
  container.scrollTop = container.scrollHeight;
  if (window.lucide) lucide.createIcons();

  try {
    const res = await fetch(`${API}/companion/query`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        project_id: currentProjectId,
        session_id: currentChatSessionId,
        query: query
      })
    });
    const data = await res.json();
    thinkBubble.remove();

    currentChatSessionId = data.session_id;

    // Render citations
    let citationsHtml = "";
    if (data.sources && data.sources.length) {
      citationsHtml = `
        <div class="mt-3 pt-3 border-t border-slate-200 space-y-1.5">
          <p class="text-[11px] font-semibold text-slate-700 flex items-center space-x-1">
            <i data-lucide="bookmark" class="w-3.5 h-3.5 text-indigo-600"></i>
            <span>Retrieved Grounding Sources (${data.sources.length}):</span>
          </p>
          <div class="grid grid-cols-1 gap-1.5">
            ${data.sources.map(s => `
              <div class="p-2 rounded bg-white border border-slate-200 text-[11px] space-y-0.5">
                <div class="flex justify-between items-center font-medium text-slate-800">
                  <span class="truncate max-w-xs">${s.paper_title}</span>
                  <span class="text-indigo-600 font-mono text-[10px]">${Math.round(s.similarity_score * 100)}% match</span>
                </div>
                <p class="text-slate-500 text-[10px] italic">"${s.snippet}"</p>
              </div>
            `).join("")}
          </div>
        </div>
      `;
    }

    const assistantBubble = document.createElement("div");
    assistantBubble.className = "flex items-start space-x-3";
    assistantBubble.innerHTML = `
      <div class="w-8 h-8 rounded-lg bg-indigo-600 flex items-center justify-center text-white flex-shrink-0">
        <i data-lucide="bot" class="w-4 h-4"></i>
      </div>
      <div class="bg-slate-100 p-4 rounded-2xl rounded-tl-none max-w-2xl text-xs text-slate-800 space-y-2">
        <div class="prose max-w-none text-xs">${marked.parse(data.content)}</div>
        ${citationsHtml}
      </div>
    `;
    container.appendChild(assistantBubble);
    container.scrollTop = container.scrollHeight;
    if (window.lucide) lucide.createIcons();
  } catch (err) {
    thinkBubble.remove();
    alert("Query error: " + err.message);
  }
}

// LITERATURE REVIEW GENERATOR
async function generateLiteratureReview() {
  if (!currentProjectId) return alert("Select a project first.");
  const btn = document.getElementById("btn-generate-review");
  const orig = btn.innerHTML;
  btn.innerHTML = `<span class="animate-spin inline-block mr-1">⌛</span> Synthesizing Literature Review...`;
  btn.disabled = true;

  try {
    const res = await fetch(`${API}/reviews/generate`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ project_id: currentProjectId })
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || "Synthesis failed");
    }
    const data = await res.json();
    renderReview(data);
    alert("Literature Review & Comparative Matrix generated successfully!");
  } catch (err) {
    alert("Error generating review: " + err.message);
  } finally {
    btn.innerHTML = orig;
    btn.disabled = false;
    if (window.lucide) lucide.createIcons();
  }
}

async function loadReviews() {
  if (!currentProjectId) return;
  try {
    const res = await fetch(`${API}/reviews?project_id=${currentProjectId}`);
    const reviews = await res.json();
    if (reviews.length) {
      renderReview(reviews[0]);
    } else {
      document.getElementById("matrix-table-body").innerHTML = `
        <tr>
          <td colspan="5" class="p-6 text-center text-slate-400">
            No review synthesized yet. Click "Synthesize Literature Review" above.
          </td>
        </tr>
      `;
      document.getElementById("review-markdown-view").innerHTML = `
        <p class="text-slate-400 italic">Synthesized document will appear here upon generation...</p>
      `;
    }
  } catch (err) {
    console.error("Failed to load reviews", err);
  }
}

function renderReview(review) {
  document.getElementById("review-title-heading").innerText = review.title;
  document.getElementById("review-markdown-view").innerHTML = marked.parse(review.synthesis_markdown);

  const tbody = document.getElementById("matrix-table-body");
  if (review.comparison_matrix && review.comparison_matrix.length) {
    tbody.innerHTML = "";
    review.comparison_matrix.forEach(row => {
      const tr = document.createElement("tr");
      tr.className = "hover:bg-slate-50/80 transition";
      tr.innerHTML = `
        <td class="p-3 font-semibold text-slate-900">${row.reference}</td>
        <td class="p-3 text-slate-700">${row.domain_focus}</td>
        <td class="p-3 font-mono text-slate-600 bg-slate-50/50">${row.key_technologies}</td>
        <td class="p-3 text-slate-600">${row.methodologies}</td>
        <td class="p-3 text-red-700 font-medium bg-red-50/30">${row.limitations}</td>
      `;
      tbody.appendChild(tr);
    });
  }
}

// EXPLAINABLE RESEARCH GAP FINDER (XAI)
async function analyzeGaps() {
  if (!currentProjectId) return alert("Select a project first.");
  const btn = document.getElementById("btn-analyze-gaps");
  const orig = btn.innerHTML;
  btn.innerHTML = `<span class="animate-spin inline-block mr-1">⌛</span> Discovering & Reasoning Gaps...`;
  btn.disabled = true;

  try {
    const res = await fetch(`${API}/gaps/analyze`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ project_id: currentProjectId })
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || "Gap analysis failed");
    }
    const gaps = await res.json();
    renderGaps(gaps);
    await checkSystemStatus();
    alert(`Discovered ${gaps.length} explainable research gaps grounded in paper limitations!`);
  } catch (err) {
    alert("Error discovering gaps: " + err.message);
  } finally {
    btn.innerHTML = orig;
    btn.disabled = false;
    if (window.lucide) lucide.createIcons();
  }
}

async function loadGaps() {
  if (!currentProjectId) return;
  try {
    const res = await fetch(`${API}/gaps?project_id=${currentProjectId}`);
    const gaps = await res.json();
    renderGaps(gaps);
  } catch (err) {
    console.error("Failed to load gaps", err);
  }
}

function renderGaps(gaps) {
  const container = document.getElementById("gaps-container");
  if (!gaps.length) {
    container.innerHTML = `
      <div class="text-center py-12 text-slate-400 text-xs bg-white rounded-2xl border border-slate-200">
        <i data-lucide="search" class="w-10 h-10 mx-auto mb-2 opacity-50"></i>
        No research gaps analyzed yet.<br>Click "Discover Research Gaps" to perform multi-document XAI inference.
      </div>
    `;
    if (window.lucide) lucide.createIcons();
    return;
  }

  container.innerHTML = "";
  gaps.forEach((g, idx) => {
    const card = document.createElement("div");
    card.className = "bg-white p-6 rounded-2xl border border-slate-200 shadow-sm space-y-4";

    const evidenceHtml = (g.evidence_papers || []).map(e => `
      <div class="p-3 rounded-lg bg-slate-50 border border-slate-100 text-xs space-y-1">
        <div class="flex justify-between items-center text-slate-800 font-semibold">
          <span>📄 ${e.paper_title}</span>
          <span class="text-slate-400 text-[10px]">(${e.paper_authors}, ${e.year || 2026})</span>
        </div>
        <p class="text-slate-600 italic">"${e.quote_or_finding}"</p>
      </div>
    `).join("");

    card.innerHTML = `
      <div class="flex justify-between items-start gap-4">
        <div>
          <div class="flex items-center space-x-2">
            <span class="px-2 py-0.5 rounded text-[10px] font-bold uppercase tracking-wider bg-indigo-50 text-indigo-700 border border-indigo-200">${g.category}</span>
            <span class="px-2 py-0.5 rounded text-[10px] font-mono font-semibold bg-emerald-50 text-emerald-700">Confidence: ${Math.round(g.confidence_score * 100)}%</span>
          </div>
          <h4 class="text-sm font-bold text-slate-900 mt-1.5">${idx + 1}. ${g.title}</h4>
        </div>
        <span class="px-2 py-1 rounded-full text-[11px] font-semibold ${g.status === 'active' ? 'bg-amber-50 text-amber-800 border border-amber-200' : 'bg-slate-100 text-slate-600'}">${g.status.toUpperCase()}</span>
      </div>

      <p class="text-xs text-slate-700 leading-relaxed">${g.description}</p>

      <!-- XAI Reasoning Box -->
      <div class="bg-indigo-50/60 p-4 rounded-xl border border-indigo-100 space-y-2">
        <div class="flex items-center space-x-1.5 text-indigo-900 font-semibold text-xs">
          <i data-lucide="brain-circuit" class="w-4 h-4 text-indigo-600"></i>
          <span>Explainable AI (XAI) Reasoning Trail</span>
        </div>
        <p class="text-xs text-indigo-950 font-medium leading-relaxed">${g.xai_reasoning}</p>
      </div>

      <!-- Supporting Literature Evidence -->
      <div class="space-y-2">
        <h5 class="text-xs font-semibold text-slate-800 flex items-center space-x-1.5">
          <i data-lucide="quote" class="w-3.5 h-3.5 text-slate-500"></i>
          <span>Substantiating Evidence from Analyzed Papers:</span>
        </h5>
        <div class="grid grid-cols-1 md:grid-cols-2 gap-2">
          ${evidenceHtml}
        </div>
      </div>

      <!-- Suggested Research Direction -->
      <div class="pt-2 border-t border-slate-100 flex items-center justify-between text-xs">
        <div class="text-slate-700">
          <strong class="text-slate-900">Recommended Future Direction:</strong> ${g.suggested_direction || 'Investigate integrated framework.'}
        </div>
      </div>
    `;
    container.appendChild(card);
  });
  if (window.lucide) lucide.createIcons();
}

// RESEARCH PAPER ASSISTANT
async function generatePaperDraft() {
  if (!currentProjectId) return alert("Select a project first.");
  const btn = document.getElementById("btn-generate-draft");
  const orig = btn.innerHTML;
  btn.innerHTML = `<span class="animate-spin inline-block mr-1">⌛</span> Compiling Paper Draft...`;
  btn.disabled = true;

  try {
    const res = await fetch(`${API}/drafts/generate`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        project_id: currentProjectId,
        title: "LUMORA: An Explainable Retrieval-Augmented Architecture for Automated Literature Review",
        target_venue: "IEEE Conference on Artificial Intelligence"
      })
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || "Draft generation failed");
    }
    currentDraft = await res.json();
    renderDraftSection(activeDraftSection);
    alert("Full academic paper draft compiled with LaTeX and BibTeX citations!");
  } catch (err) {
    alert("Error generating draft: " + err.message);
  } finally {
    btn.innerHTML = orig;
    btn.disabled = false;
    if (window.lucide) lucide.createIcons();
  }
}

async function loadDrafts() {
  if (!currentProjectId) return;
  try {
    const res = await fetch(`${API}/drafts?project_id=${currentProjectId}`);
    const drafts = await res.json();
    if (drafts.length) {
      currentDraft = drafts[0];
      renderDraftSection(activeDraftSection);
    } else {
      currentDraft = null;
      document.getElementById("draft-editor-textarea").value = "";
    }
  } catch (err) {
    console.error("Failed to load drafts", err);
  }
}

function switchDraftSection(secName) {
  activeDraftSection = secName;
  document.querySelectorAll(".draft-sec-btn").forEach(el => {
    el.classList.remove("bg-indigo-50", "text-indigo-700", "font-semibold", "border-indigo-200");
    el.classList.add("text-slate-700", "border-transparent");
  });
  const btn = document.getElementById(`btn-sec-${secName}`);
  if (btn) {
    btn.classList.add("bg-indigo-50", "text-indigo-700", "font-semibold", "border-indigo-200");
    btn.classList.remove("border-transparent");
  }
  renderDraftSection(secName);
}

function renderDraftSection(secName) {
  const textarea = document.getElementById("draft-editor-textarea");
  const titleEl = document.getElementById("draft-section-title");
  if (!currentDraft) {
    textarea.value = "No draft generated yet. Click 'Generate Full Draft' above.";
    return;
  }

  const map = {
    abstract: { title: "Abstract", text: currentDraft.abstract },
    intro: { title: "1. Introduction & Motivation", text: currentDraft.introduction },
    related: { title: "2. Related Work", text: currentDraft.related_work },
    gaps_sec: { title: "3. Problem Formulation & Research Gaps", text: currentDraft.problem_formulation },
    methodology: { title: "4. Proposed Methodology", text: currentDraft.proposed_methodology },
    conclusion: { title: "5. Conclusion & Future Work", text: currentDraft.conclusion_and_future_work },
    bibtex: { title: "References & BibTeX Citations", text: currentDraft.bibtex_references },
  };

  const item = map[secName] || map.abstract;
  titleEl.innerText = item.title;
  textarea.value = item.text || "";
}

async function saveDraftSection() {
  if (!currentDraft) return;
  const textarea = document.getElementById("draft-editor-textarea");
  const payload = {};
  
  if (activeDraftSection === "abstract") payload.abstract = textarea.value;
  else if (activeDraftSection === "intro") payload.introduction = textarea.value;
  else if (activeDraftSection === "related") payload.related_work = textarea.value;
  else if (activeDraftSection === "gaps_sec") payload.problem_formulation = textarea.value;
  else if (activeDraftSection === "methodology") payload.proposed_methodology = textarea.value;
  else if (activeDraftSection === "conclusion") payload.conclusion_and_future_work = textarea.value;
  else if (activeDraftSection === "bibtex") payload.bibtex_references = textarea.value;

  try {
    const res = await fetch(`${API}/drafts/${currentDraft.id}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    currentDraft = await res.json();
    alert("Section changes saved successfully!");
  } catch (err) {
    alert("Save failed: " + err.message);
  }
}

function exportLatex() {
  if (!currentDraft) return alert("Generate a paper draft first.");
  window.open(`${API}/drafts/${currentDraft.id}/export/latex`, "_blank");
}

function exportBibtex() {
  if (!currentDraft) return alert("Generate a paper draft first.");
  window.open(`${API}/drafts/${currentDraft.id}/export/bibtex`, "_blank");
}

// Helpers
function openModal(id) {
  document.getElementById(id).classList.remove("hidden");
}
function closeModal(id) {
  document.getElementById(id).classList.add("hidden");
}
function escapeHtml(str) {
  return str.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}

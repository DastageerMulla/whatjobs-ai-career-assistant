const esc = (value) => String(value ?? "").replace(
  /[&<>'"]/g,
  (character) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", "'": "&#39;", '"': "&quot;",
  })[character],
);

async function api(url, options = {}) {
  const headers = new Headers(options.headers || {});
  if (!(options.body instanceof FormData)) headers.set("Content-Type", "application/json");
  const response = await fetch(url, { ...options, headers });
  const contentType = response.headers.get("content-type") || "";
  let body;
  if (contentType.includes("application/json")) {
    body = await response.json();
  } else {
    const text = await response.text();
    body = { error: { message: text.includes("<!doctype")
      ? `The server returned an HTML error (${response.status}). Restart the current project and try again.`
      : text || "The server returned an unexpected response." } };
  }
  if (!response.ok) throw new Error(body.error?.message || `Request failed (${response.status})`);
  return body;
}

function money(value, currency = "GBP") {
  return new Intl.NumberFormat("en-GB", {
    style: "currency", currency, maximumFractionDigits: 0,
  }).format(value);
}

function jobs(items) {
  if (!items?.length) return "<p>No matching sample jobs are currently available.</p>";
  return items.map((job) => `
    <div class="job">
      <b>${esc(job.title)}</b>${job.company_name ? ` · ${esc(job.company_name)}` : ""}<br>
      <span>${esc(job.location)} · ${money(job.salary_min, job.currency)}–${money(job.salary_max, job.currency)}</span><br>
      <a href="${esc(job.apply_url)}">Apply on WhatJobs</a>
    </div>
  `).join("");
}

function bind(id, handler) {
  const form = document.getElementById(id);
  if (!form) return;
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const button = form.querySelector("button");
    button.disabled = true;
    try { await handler(new FormData(form)); } finally { button.disabled = false; }
  });
}

function fail(target, error) {
  target.innerHTML = `<div class="error"><b>Unable to complete the request.</b><br>${esc(error.message)}</div>`;
}

const resumeFileInput = document.getElementById("resume-file");
const resumeActions = document.getElementById("resume-actions");

function resetResumeSelection(message = "No resume selected · PDF, DOCX or TXT · maximum 5 MB") {
  if (!resumeFileInput) return;
  resumeFileInput.value = "";
  const status = document.getElementById("resume-file-status");
  status.textContent = message;
  status.classList.remove("selected", "invalid");
  if (resumeActions) resumeActions.hidden = true;
}

if (resumeFileInput) {
  resumeFileInput.addEventListener("change", () => {
    const status = document.getElementById("resume-file-status");
    const file = resumeFileInput.files?.[0];
    if (!file) {
      status.textContent = "No resume selected · PDF, DOCX or TXT · maximum 5 MB";
      status.classList.remove("selected", "invalid");
      if (resumeActions) resumeActions.hidden = true;
      return;
    }
    const extension = file.name.toLowerCase().split(".").pop();
    if (!["pdf", "docx", "txt"].includes(extension)) {
      resumeFileInput.value = "";
      status.textContent = "Unsupported file. Use PDF, DOCX, or TXT. Legacy .doc files must be saved as .docx.";
      status.classList.add("invalid");
      if (resumeActions) resumeActions.hidden = true;
      return;
    }
    if (file.size > 5 * 1024 * 1024) {
      resumeFileInput.value = "";
      status.textContent = "This file is larger than 5 MB. Choose a smaller resume.";
      status.classList.add("invalid");
      if (resumeActions) resumeActions.hidden = true;
      return;
    }
    status.textContent = `Ready to upload: ${file.name} · ${(file.size / 1024).toFixed(1)} KB`;
    status.classList.remove("invalid");
    status.classList.add("selected");
    if (resumeActions) resumeActions.hidden = false;
  });

  document.getElementById("replace-resume").addEventListener("click", () => {
    resumeFileInput.click();
  });
  document.getElementById("remove-resume").addEventListener("click", () => {
    resetResumeSelection("Resume removed. Choose another file whenever you are ready.");
  });
}

bind("market-form", async (data) => {
  const output = document.getElementById("market-result");
  output.innerHTML = '<p class="loading">Loading market data…</p>';
  try {
    const role = data.get("role").toLowerCase().replaceAll(" ", "-");
    const result = await api(`/api/v1/markets/${role}/${encodeURIComponent(data.get("location"))}`);
    const companies = result.top_companies.map((company) => `
      <div class="company-result"><span>${esc(company.name.slice(0, 1))}</span><div><b>${esc(company.name)}</b><small>${esc(company.industry)}</small></div></div>
    `).join("");
    const salary = result.salary;
    output.innerHTML = `
      <section class="query-summary"><div><span class="eyebrow">Your market search</span><h2>${esc(result.role)} jobs in ${esc(result.location)}</h2></div><span class="demand-badge">${esc(result.demand)} demand</span></section>
      <section class="metric-grid">
        <article class="metric-card"><span>Available jobs</span><strong>${result.job_count}</strong><small>matching sample listings</small></article>
        <article class="metric-card accent"><span>Average salary</span><strong>${salary ? money(salary.average, salary.currency) : "—"}</strong><small>typical annual pay</small></article>
        <article class="metric-card"><span>Minimum salary</span><strong>${salary ? money(salary.minimum, salary.currency) : "—"}</strong><small>lower market range</small></article>
        <article class="metric-card"><span>Maximum salary</span><strong>${salary ? money(salary.maximum, salary.currency) : "—"}</strong><small>upper market range</small></article>
      </section>
      <section class="market-detail-grid">
        <article class="card"><div class="section-heading"><div><span class="eyebrow">Employers</span><h2>Top hiring companies</h2></div></div><div class="company-results">${companies}</div></article>
        <article class="card"><div class="section-heading"><div><span class="eyebrow">Explore</span><h2>Popular related roles</h2></div></div><div class="related-role-list">${result.related_roles.map((roleName) => `<span>${esc(roleName)}</span>`).join("")}</div></article>
      </section>
      <section class="card job-results-card"><div class="section-heading"><div><span class="eyebrow">Current opportunities</span><h2>${result.job_count} ${esc(result.role)} jobs in ${esc(result.location)}</h2></div></div>${jobs(result.jobs)}</section>`;
  } catch (error) { fail(output, error); }
});

bind("company-form", async (data) => {
  const output = document.getElementById("company-result");
  output.innerHTML = '<p class="loading">Loading company…</p>';
  try {
    const result = await api(`/api/v1/companies/${encodeURIComponent(data.get("slug"))}`);
    const company = result.company;
    output.innerHTML = `
      <div class="result-grid">
        <article class="card">
          <span class="pill">${company.verified ? "Verified company" : "Sample company"}</span>
          <h2>${esc(company.name)}</h2><p>${esc(company.description)}</p>
          <p><b>${esc(company.industry)}</b> · ${esc(company.headquarters)}</p>
          <p>${result.jobs.length} open sample roles</p>
        </article>
        <article class="card"><h2>Available jobs</h2>${jobs(result.jobs)}</article>
      </div>`;
  } catch (error) { fail(output, error); }
});

bind("career-form", async (data) => {
  const output = document.getElementById("career-result");
  output.innerHTML = '<p class="loading">Gemini is analysing the profile and resume…</p>';
  try {
    const result = await api("/api/v1/career-matches", { method: "POST", body: data });
    const resumeNotice = result.resume
      ? `<div class="card result-resume-notice"><div><b>Resume used for this result:</b> ${esc(result.resume.filename)} · ${result.resume.characters_extracted} characters extracted${result.resume.truncated ? " · shortened to the safe limit" : ""}</div><div><button type="button" class="secondary-button" data-resume-action="replace">Use Different Resume</button><button type="button" class="danger-link-button" data-resume-action="remove">Remove for Next Search</button></div></div>`
      : "";
    output.innerHTML = `${resumeNotice}<div class="result-grid">${result.matches.map((match) => `
      <article class="card">
        <span class="pill">${match.match_score}% match</span><h2>${esc(match.role)}</h2>
        <p>${esc(match.suitability_reason)}</p>
        <p><b>Transferable:</b> ${match.transferable_skills.map(esc).join(", ")}</p>
        <p><b>Develop:</b> ${match.missing_skills.map(esc).join(", ") || "None identified"}</p>
        ${match.salary ? `<p class="salary">${money(match.salary.average, match.salary.currency)} average</p>` : ""}
        ${jobs(match.jobs)}
      </article>`).join("")}</div>`;
  } catch (error) { fail(output, error); }
});

document.addEventListener("click", (event) => {
  const action = event.target.closest("[data-resume-action]");
  if (!action || !resumeFileInput) return;
  if (action.dataset.resumeAction === "replace") {
    resumeFileInput.click();
    resumeFileInput.scrollIntoView({ behavior: "smooth", block: "center" });
  } else {
    resetResumeSelection("Resume removed for the next search. Previous results remain visible.");
    resumeFileInput.scrollIntoView({ behavior: "smooth", block: "center" });
  }
});

const interviewProfileForm = document.getElementById("interview-profile-form");
const interviewChatForm = document.getElementById("interview-chat-form");
const interviewMessages = document.getElementById("interview-messages");
let interviewProfile = null;
let interviewHistory = [];

function appendChatMessage(role, content) {
  const empty = interviewMessages.querySelector(".empty-chat");
  if (empty) empty.remove();
  const message = document.createElement("article");
  message.className = `chat-message ${role}`;
  const safeContent = esc(content);
  const formattedContent = role === "assistant"
    ? safeContent
      .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
      .replace(/`([^`]+)`/g, "<code>$1</code>")
      .replace(/^\s*[-*]\s+(.+)$/gm, "• $1")
      .replaceAll("\n", "<br>")
    : safeContent.replaceAll("\n", "<br>");
  message.innerHTML = `<span>${role === "user" ? "You" : "W?"}</span><div>${formattedContent}</div>`;
  interviewMessages.appendChild(message);
  interviewMessages.scrollTop = interviewMessages.scrollHeight;
}

function appendStarterQuestion(question, index) {
  const card = document.createElement("article");
  card.className = "starter-question";
  card.innerHTML = `
    <div class="starter-question-header"><span>Question ${index + 1}</span><span>${esc(question.category)} · ${esc(question.difficulty)}</span></div>
    <h3>${esc(question.question)}</h3>
    <div class="answer-section"><b>How to structure your answer</b><ul>${question.answer_guidance.map((item) => `<li>${esc(item)}</li>`).join("")}</ul></div>
    <details><summary>View a sample answer</summary><p>${esc(question.sample_answer)}</p></details>
    <p class="skills-tested"><b>Skills assessed:</b> ${question.skills_assessed.map(esc).join(", ")}</p>`;
  interviewMessages.appendChild(card);
}

if (interviewProfileForm && interviewChatForm) {
  interviewProfileForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const data = new FormData(interviewProfileForm);
    interviewProfile = {
      role: data.get("role"),
      experience_level: data.get("experience_level"),
      skills: data.get("skills").split(",").map((item) => item.trim()).filter(Boolean),
      job_description: data.get("job_description") || null,
    };
    interviewHistory = [];
    interviewMessages.innerHTML = '<p class="chat-thinking">Gemini is creating questions and sample answers for your profile…</p>';
    document.getElementById("chat-context").textContent = `${interviewProfile.role} · ${interviewProfile.experience_level} level`;
    const questionInput = document.getElementById("interview-question");
    const chatButton = interviewChatForm.querySelector("button");
    const startButton = interviewProfileForm.querySelector("button");
    const chatActions = document.getElementById("chat-actions");
    questionInput.disabled = true;
    chatButton.disabled = true;
    startButton.disabled = true;
    chatActions.hidden = true;
    try {
      const result = await api("/api/v1/interview-practice", {
        method: "POST",
        body: JSON.stringify({ ...interviewProfile, cv_text: null }),
      });
      interviewMessages.innerHTML = "";
      appendChatMessage("assistant", `Here are tailored ${interviewProfile.role} interview questions with strong answer approaches.`);
      result.questions.forEach(appendStarterQuestion);
      const invitation = "Would you like more questions, a mock interview, or help improving one of your answers? You can choose an option below or type your own question.";
      appendChatMessage("assistant", invitation);
      interviewHistory = [{ role: "assistant", content: invitation }];
      questionInput.disabled = false;
      chatButton.disabled = false;
      chatActions.hidden = false;
      questionInput.focus();
    } catch (error) {
      interviewMessages.innerHTML = "";
      appendChatMessage("assistant", `I could not create the starter questions: ${error.message}`);
    } finally {
      startButton.disabled = false;
    }
  });

  interviewChatForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (!interviewProfile) return;
    const questionInput = document.getElementById("interview-question");
    const question = questionInput.value.trim();
    if (!question) return;
    appendChatMessage("user", question);
    questionInput.value = "";
    const button = interviewChatForm.querySelector("button");
    button.disabled = true;
    const thinking = document.createElement("p");
    thinking.className = "chat-thinking";
    thinking.textContent = "Gemini is preparing a focused answer…";
    interviewMessages.appendChild(thinking);
    try {
      const result = await api("/api/v1/interview-chat", {
        method: "POST",
        body: JSON.stringify({ ...interviewProfile, question, history: interviewHistory }),
      });
      thinking.remove();
      appendChatMessage("assistant", result.answer);
      interviewHistory.push({ role: "user", content: question });
      interviewHistory.push({ role: "assistant", content: result.answer });
      interviewHistory = interviewHistory.slice(-12);
    } catch (error) {
      thinking.remove();
      appendChatMessage("assistant", `I could not answer that question: ${error.message}`);
    } finally {
      button.disabled = false;
      questionInput.focus();
    }
  });

  document.getElementById("chat-actions").addEventListener("click", (event) => {
    const action = event.target.closest("[data-chat-question]");
    if (!action || !interviewProfile) return;
    const questionInput = document.getElementById("interview-question");
    questionInput.value = action.dataset.chatQuestion;
    interviewChatForm.requestSubmit();
  });
}

const state = {
  subjects: [],
  topics: [],
  currentTopic: null
};

const els = {
  runtimeStatus: document.querySelector("#runtimeStatus"),
  subjectSelect: document.querySelector("#subjectSelect"),
  topicSelect: document.querySelector("#topicSelect"),
  minutesInput: document.querySelector("#minutesInput"),
  answersInput: document.querySelector("#answersInput"),
  outputTitle: document.querySelector("#outputTitle"),
  outputBox: document.querySelector("#outputBox"),
  progressBody: document.querySelector("#progressBody"),
  progressCount: document.querySelector("#progressCount"),
  sessionsList: document.querySelector("#sessionsList"),
  sessionCount: document.querySelector("#sessionCount")
};

const buttons = {
  plan: document.querySelector("#planBtn"),
  learn: document.querySelector("#learnBtn"),
  quiz: document.querySelector("#quizBtn"),
  practical: document.querySelector("#practicalBtn"),
  evaluate: document.querySelector("#evaluateBtn"),
  refresh: document.querySelector("#refreshBtn")
};

async function api(path, options = {}) {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options
  });
  if (!response.ok) {
    const text = await response.text();
    throw new Error(text || `Request failed: ${response.status}`);
  }
  return response.json();
}

function pretty(value) {
  if (typeof value === "string") {
    try {
      return JSON.stringify(JSON.parse(value), null, 2);
    } catch {
      return value;
    }
  }
  return JSON.stringify(value, null, 2);
}

function setBusy(isBusy) {
  Object.values(buttons).forEach((button) => {
    button.disabled = isBusy;
  });
}

function selectedTopic() {
  const topicId = els.topicSelect.value;
  return state.topics.find((topic) => topic.id === topicId) || null;
}

function renderSubjects() {
  els.subjectSelect.innerHTML = state.subjects
    .map((subject) => `<option value="${subject.id}">${subject.name}</option>`)
    .join("");
}

function renderTopics() {
  const subjectId = els.subjectSelect.value;
  const topics = state.topics.filter((topic) => topic.subject_id === subjectId);
  els.topicSelect.innerHTML = topics
    .map((topic) => `<option value="${topic.id}">${topic.name}</option>`)
    .join("");
  state.currentTopic = selectedTopic();
}

function renderProgress(rows) {
  els.progressCount.textContent = `${rows.length} topics`;
  els.progressBody.innerHTML = rows
    .map((row) => {
      const score = `${row.conceptual_score || 0}/10`;
      const next = row.next_revision_at ? new Date(row.next_revision_at).toLocaleString() : "Not scheduled";
      return `
        <tr>
          <td>${row.subject}</td>
          <td>${row.topic}</td>
          <td><span class="status-pill">${row.status}</span></td>
          <td>${score}</td>
          <td>${next}</td>
        </tr>
      `;
    })
    .join("");
}

function renderSessions(rows) {
  els.sessionCount.textContent = `${rows.length} saved`;
  els.sessionsList.innerHTML = rows
    .map((row) => {
      const date = new Date(row.created_at).toLocaleString();
      return `
        <div class="session-item">
          <strong>${row.session_type.toUpperCase()} - ${row.topic}</strong>
          <span>${row.subject} - ${date}</span>
        </div>
      `;
    })
    .join("");
}

async function loadRuntime() {
  const data = await api("/health");
  const ollama = data.ollama;
  const installed = ollama.installed_models.length
    ? ollama.installed_models.join(", ")
    : "no local models";
  els.runtimeStatus.textContent = ollama.reachable
    ? `Ollama ready check: ${ollama.configured_model}; installed: ${installed}`
    : `Ollama is not running. Start it and pull ${ollama.configured_model}.`;
}

async function loadBaseData() {
  const [subjectsData, topicsData] = await Promise.all([
    api("/subjects"),
    api("/topics")
  ]);
  state.subjects = subjectsData.subjects;
  state.topics = topicsData.topics;
  renderSubjects();
  renderTopics();
}

async function refreshTables() {
  const [progressData, sessionsData] = await Promise.all([
    api("/progress"),
    api("/sessions")
  ]);
  renderProgress(progressData.progress);
  renderSessions(sessionsData.sessions);
}

async function runAction(action) {
  const topic = selectedTopic();
  if (!topic) return;

  const basePayload = {
    subject: topic.subject_name,
    topic: topic.name,
    topic_id: topic.id
  };
  const endpoint = {
    learn: "/session/learn",
    quiz: "/session/quiz",
    practical: "/session/practical"
  }[action];

  setBusy(true);
  els.outputTitle.textContent = `${action[0].toUpperCase()}${action.slice(1)}: ${topic.name}`;
  els.outputBox.textContent = "Running local agent...";
  try {
    const data = await api(endpoint, {
      method: "POST",
      body: JSON.stringify(basePayload)
    });
    els.outputBox.textContent = pretty(data);
    await refreshTables();
  } catch (error) {
    els.outputBox.textContent = error.message;
  } finally {
    setBusy(false);
  }
}

async function planSession() {
  const subjectId = els.subjectSelect.value;
  setBusy(true);
  els.outputTitle.textContent = "Plan";
  els.outputBox.textContent = "Planning next session...";
  try {
    const data = await api("/session/plan", {
      method: "POST",
      body: JSON.stringify({
        available_minutes: Number(els.minutesInput.value || 60),
        preferred_subject_id: subjectId
      })
    });
    els.outputBox.textContent = pretty(data);
    if (data.topic_id) {
      els.topicSelect.value = data.topic_id;
    }
    await refreshTables();
  } catch (error) {
    els.outputBox.textContent = error.message;
  } finally {
    setBusy(false);
  }
}

async function evaluateAnswers() {
  const topic = selectedTopic();
  if (!topic) return;
  setBusy(true);
  els.outputTitle.textContent = `Evaluation: ${topic.name}`;
  els.outputBox.textContent = "Evaluating answers...";
  try {
    const data = await api("/session/evaluate", {
      method: "POST",
      body: JSON.stringify({
        subject: topic.subject_name,
        topic: topic.name,
        topic_id: topic.id,
        answers: els.answersInput.value
      })
    });
    els.outputBox.textContent = pretty(data);
    await refreshTables();
  } catch (error) {
    els.outputBox.textContent = error.message;
  } finally {
    setBusy(false);
  }
}

async function boot() {
  await api("/init-db", { method: "POST", body: "{}" });
  await loadRuntime();
  await loadBaseData();
  await refreshTables();
}

els.subjectSelect.addEventListener("change", renderTopics);
els.topicSelect.addEventListener("change", () => {
  state.currentTopic = selectedTopic();
});
buttons.plan.addEventListener("click", planSession);
buttons.learn.addEventListener("click", () => runAction("learn"));
buttons.quiz.addEventListener("click", () => runAction("quiz"));
buttons.practical.addEventListener("click", () => runAction("practical"));
buttons.evaluate.addEventListener("click", evaluateAnswers);
buttons.refresh.addEventListener("click", async () => {
  await loadRuntime();
  await loadBaseData();
  await refreshTables();
});

boot().catch((error) => {
  els.outputBox.textContent = error.message;
});

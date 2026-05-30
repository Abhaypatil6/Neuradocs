const chatHistory = document.getElementById("chatHistory");
const queryForm = document.getElementById("queryForm");
const questionInput = document.getElementById("questionInput");
const topKInput = document.getElementById("topKInput");
const ingestButton = document.getElementById("ingestButton");
const urlInput = document.getElementById("urlInput");
const namespaceInput = document.getElementById("namespaceInput");
const ingestStatus = document.getElementById("ingestStatus");
const themeToggle = document.getElementById("themeToggle");
const docCount = document.getElementById("docCount");
const chunkCount = document.getElementById("chunkCount");
const vectorCount = document.getElementById("vectorCount");
const sourceList = document.getElementById("sourceList");

const state = {
  namespace: "",
  recentSources: [],
};

function appendMessage(role, text, sources = []) {
  const article = document.createElement("article");
  article.className = `message ${role}`;
  article.innerHTML = `
    <div class="avatar">${role === "assistant" ? "AI" : "You"}</div>
    <div class="bubble">
      <p>${text.replace(/\n/g, "<br/>")}</p>
      ${
        sources.length
          ? `<div class="sources">${sources
              .map(
                (source) =>
                  `<a href="${source.url}" target="_blank" rel="noreferrer">${source.title || source.url}</a>`,
              )
              .join("")}</div>`
          : ""
      }
    </div>
  `;
  chatHistory.appendChild(article);
  chatHistory.scrollTop = chatHistory.scrollHeight;
}

async function refreshStats() {
  const response = await fetch("/stats");
  if (!response.ok) {
    return;
  }
  const stats = await response.json();
  docCount.textContent = stats.documents;
  chunkCount.textContent = stats.chunks;
  vectorCount.textContent = stats.vectors;
}

function renderSources() {
  sourceList.innerHTML = state.recentSources
    .slice(-6)
    .reverse()
    .map((source) => `<li>${source.title}<br/><small>${source.url}</small></li>`)
    .join("");
}

ingestButton.addEventListener("click", async () => {
  const urls = urlInput.value
    .split("\n")
    .map((entry) => entry.trim())
    .filter(Boolean);

  ingestStatus.textContent = "Indexing documentation...";
  ingestButton.disabled = true;
  state.namespace = namespaceInput.value.trim();

  try {
    const response = await fetch("/ingest", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ urls, namespace: state.namespace || null }),
    });
    const payload = await response.json();
    if (!response.ok) {
      throw new Error(payload.detail || "Ingestion failed");
    }
    ingestStatus.textContent = `Indexed ${payload.indexed_documents} documents and ${payload.indexed_chunks} chunks.`;
    state.recentSources.push(...payload.documents);
    renderSources();
    refreshStats();
  } catch (error) {
    ingestStatus.textContent = error.message;
  } finally {
    ingestButton.disabled = false;
  }
});

queryForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const question = questionInput.value.trim();
  if (!question) return;

  appendMessage("user", question);
  appendMessage("assistant", "Searching indexed documentation...");
  const pendingNode = chatHistory.lastElementChild;

  try {
    const response = await fetch("/query", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        question,
        top_k: Number(topKInput.value),
        namespace: state.namespace || null,
      }),
    });
    const payload = await response.json();
    if (!response.ok) {
      throw new Error(payload.detail || "Query failed");
    }
    pendingNode.remove();
    appendMessage("assistant", payload.answer, payload.sources);
    questionInput.value = "";
  } catch (error) {
    pendingNode.remove();
    appendMessage("assistant", `Request failed: ${error.message}`);
  }
});

themeToggle.addEventListener("click", () => {
  document.body.classList.toggle("light");
});

refreshStats();

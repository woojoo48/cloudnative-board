// 게시판 프론트엔드: /api 로 백엔드를 호출한다 (Ingress가 /api 를 백엔드로 보냄)
const API = "/api/posts";

const $ = (id) => document.getElementById(id);
const form = $("post-form");

function showMessage(text, isError = false) {
  const el = $("message");
  el.textContent = text;
  el.className = isError ? "error" : "ok";
}

async function request(url, options = {}) {
  const res = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.error || `HTTP ${res.status}`);
  }
  return res.status === 204 ? null : res.json();
}

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function renderPost(post) {
  const li = el("li", "post");
  const head = el("div", "post-head");
  head.append(el("strong", "", `#${post.id} ${post.title}`));
  head.append(el("span", "meta", `${post.author} · ${new Date(post.updated_at).toLocaleString()}`));
  li.append(head);
  li.append(el("p", "post-content", post.content));

  const actions = el("div", "buttons");
  const edit = el("button", "small", "수정");
  edit.type = "button";
  edit.onclick = () => startEdit(post);
  const del = el("button", "small danger", "삭제");
  del.type = "button";
  del.onclick = () => removePost(post.id);
  actions.append(edit, del);
  li.append(actions);
  return li;
}

async function loadPosts() {
  try {
    const posts = await request(API);
    const list = $("post-list");
    list.replaceChildren(...posts.map(renderPost));
    if (posts.length === 0) list.append(el("li", "empty", "아직 글이 없어요."));
  } catch (e) {
    showMessage(`목록을 불러오지 못했어요: ${e.message}`, true);
  }
}

function startEdit(post) {
  $("post-id").value = post.id;
  $("title").value = post.title;
  $("author").value = post.author;
  $("author").disabled = true;
  $("content").value = post.content;
  $("form-title").textContent = `#${post.id} 수정`;
  $("submit-btn").textContent = "수정 저장";
  $("cancel-btn").hidden = false;
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function resetForm() {
  form.reset();
  $("post-id").value = "";
  $("author").disabled = false;
  $("form-title").textContent = "새 글 작성";
  $("submit-btn").textContent = "작성";
  $("cancel-btn").hidden = true;
}

async function removePost(id) {
  if (!confirm(`#${id} 글을 삭제할까요?`)) return;
  try {
    await request(`${API}/${id}`, { method: "DELETE" });
    showMessage(`#${id} 글을 삭제했어요.`);
    loadPosts();
  } catch (e) {
    showMessage(`삭제 실패: ${e.message}`, true);
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const id = $("post-id").value;
  const body = {
    title: $("title").value,
    content: $("content").value,
    author: $("author").value,
  };
  try {
    if (id) {
      await request(`${API}/${id}`, { method: "PUT", body: JSON.stringify(body) });
      showMessage(`#${id} 글을 수정했어요.`);
    } else {
      const post = await request(API, { method: "POST", body: JSON.stringify(body) });
      showMessage(`#${post.id} 글을 작성했어요.`);
    }
    resetForm();
    loadPosts();
  } catch (e) {
    showMessage(`저장 실패: ${e.message}`, true);
  }
});

$("cancel-btn").onclick = resetForm;
$("reload-btn").onclick = loadPosts;

async function loadVersions() {
  fetch("version.txt").then((r) => r.text()).then((t) => ($("fe-version").textContent = t.trim())).catch(() => {});
  request("/api/health").then((h) => ($("be-version").textContent = h.version)).catch(() => {});
}

loadVersions();
loadPosts();

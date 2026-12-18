const $ = (id) => document.getElementById(id);
let currentTicketId = null;
function escapeHtml(value) { return String(value ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c])); }
function renderSources(items) {
  if (!items || !items.length) return '<p class="muted">No relevant sources found. Human review is recommended.</p>';
  return items.map(d => `<article class="source"><strong>${escapeHtml(d.title)} (${escapeHtml(d.id)})</strong><div class="meta">${escapeHtml(d.source)} · ${escapeHtml(d.category)} · score ${escapeHtml(d.score)}</div><p>${escapeHtml(d.content)}</p></article>`).join("");
}
async function loadTickets() {
  try {
    const res = await fetch("/api/tickets");
    const items = await res.json();
    $("tickets").innerHTML = items.length ? items.slice(0,10).map(t => `<div class="ticket"><div><strong>#${t.id} · ${escapeHtml(t.category)}</strong><p>${escapeHtml(t.message.slice(0,120))}</p></div><span class="tag">${escapeHtml(t.status)}</span></div>`).join("") : '<p class="muted">No tickets yet. Submit the first ticket above.</p>';
  } catch { $("tickets").innerHTML = '<p class="muted">Could not load tickets.</p>'; }
}
$("ticketForm").addEventListener("submit", async (event) => {
  event.preventDefault(); $("error").classList.add("hidden");
  const button = event.submitter; if (button) { button.disabled = true; button.textContent = "Analyzing…"; }
  try {
    const res = await fetch("/api/tickets", {method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({message:$("message").value,customer_email:$("email").value || null})});
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Request failed");
    currentTicketId = data.id;
    $("result").classList.remove("hidden"); $("category").textContent = data.category;
    $("confidence").textContent = `${Math.round(data.confidence*100)}% (heuristic)`;
    $("reply").textContent = data.suggested_reply; $("sources").innerHTML = renderSources(data.sources);
    $("mode").textContent = data.generation_mode;
    if (data.warning) { $("error").textContent = data.warning; $("error").classList.remove("hidden"); }
    await loadTickets(); $("result").scrollIntoView({behavior:"smooth",block:"start"});
  } catch (e) { $("error").textContent = e.message; $("error").classList.remove("hidden"); }
  finally { if (button) {button.disabled=false;button.innerHTML='Analyze ticket <span>→</span>';} }
});
async function setStatus(status) {
  if (!currentTicketId) return;
  const res = await fetch(`/api/tickets/${currentTicketId}/status`,{method:"PATCH",headers:{"Content-Type":"application/json"},body:JSON.stringify({status})});
  if (!res.ok) { alert("Could not update status."); return; }
  await loadTickets();
}
$("approve").addEventListener("click",()=>setStatus("approved"));
$("escalate").addEventListener("click",()=>setStatus("escalated"));
$("refresh").addEventListener("click",loadTickets);
$("searchForm").addEventListener("submit",async(e)=>{
  e.preventDefault(); $("searchResults").innerHTML='<p class="muted">Searching…</p>';
  try {
    const res=await fetch("/api/search",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({query:$("query").value,top_k:3})});
    const data=await res.json(); if(!res.ok) throw new Error(data.detail||"Search failed");
    $("searchResults").innerHTML=renderSources(data.results);
  } catch(err) {$("searchResults").innerHTML=`<p class="error">${escapeHtml(err.message)}</p>`;}
});
loadTickets();

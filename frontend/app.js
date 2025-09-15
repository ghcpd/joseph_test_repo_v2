const API_BASE = 'http://localhost:5000/api';

async function fetchEvents(params = {}) {
  const qs = new URLSearchParams(params).toString();
  const res = await fetch(`${API_BASE}/events${qs ? '?' + qs : ''}`);
  return res.json();
}

async function createEvent(data) {
  const res = await fetch(`${API_BASE}/events`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data)
  });
  if (!res.ok) {
    const err = await res.json();
  alert('Create failed: ' + err.message);
    throw new Error(err.message);
  }
  return res.json();
}

async function updateEvent(id, data) {
  const res = await fetch(`${API_BASE}/events/${id}`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(data)
  });
  if (!res.ok) {
    const err = await res.json();
  alert('Update failed: ' + err.message);
    throw new Error(err.message);
  }
  return res.json();
}

async function deleteEvent(id) {
  const res = await fetch(`${API_BASE}/events/${id}`, { method: 'DELETE' });
  if (!res.ok && res.status !== 204) {
    const err = await res.json();
  alert('Delete failed: ' + err.message);
    throw new Error(err.message);
  }
}

function formatDate(dtStr) {
  try {
    const d = new Date(dtStr);
    return d.toLocaleString();
  } catch {
    return dtStr;
  }
}

function renderEvents(list) {
  const container = document.getElementById('events');
  container.innerHTML = '';
  const tpl = document.getElementById('event-item-template');
  list.forEach(ev => {
    const node = tpl.content.firstElementChild.cloneNode(true);
    node.dataset.id = ev.id;
    node.querySelector('.title').textContent = ev.title;
    node.querySelector('.time').textContent = `${formatDate(ev.start_time)} - ${formatDate(ev.end_time)}`;
    node.style.borderLeft = `6px solid ${ev.color || '#2196f3'}`;
    node.querySelector('.desc').textContent = ev.description || '';
  node.querySelector('.location').textContent = ev.location ? 'Location: ' + ev.location : '';

    node.querySelector('.edit-btn').addEventListener('click', () => startEdit(ev, node));
    node.querySelector('.delete-btn').addEventListener('click', async () => {
  if (confirm('Are you sure to delete?')) {
        await deleteEvent(ev.id);
        loadEvents();
      }
    });

    node.addEventListener('click', (e) => {
      if (e.target.closest('button')) return; // action buttons skip
      node.querySelector('.details').classList.toggle('hidden');
    });

    container.appendChild(node);
  });
}

async function loadEvents() {
  const keyword = document.getElementById('keyword').value.trim();
  const list = await fetchEvents(keyword ? { q: keyword } : {});
  renderEvents(list);
}

function isoLocal(dtInput) {
  const d = new Date(dtInput);
  d.setMinutes(d.getMinutes() - d.getTimezoneOffset());
  return d.toISOString().slice(0,16);
}

function startEdit(ev, node) {
  const form = document.getElementById('event-form');
  form.dataset.editId = ev.id;
  form.title.value = ev.title;
  form.start_time.value = isoLocal(ev.start_time);
  form.end_time.value = isoLocal(ev.end_time);
  form.location.value = ev.location || '';
  form.color.value = ev.color || '#2196f3';
  form.description.value = ev.description || '';
  form.querySelector('button[type="submit"]').textContent = 'Update';
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

function resetForm() {
  const form = document.getElementById('event-form');
  form.reset();
  delete form.dataset.editId;
  form.querySelector('button[type="submit"]').textContent = 'Save';
}

function collectForm() {
  const form = document.getElementById('event-form');
  const payload = {
    title: form.title.value.trim(),
    start_time: new Date(form.start_time.value).toISOString(),
    end_time: new Date(form.end_time.value).toISOString(),
    location: form.location.value.trim() || null,
    color: form.color.value || null,
    description: form.description.value.trim() || null,
  };
  return payload;
}

document.getElementById('event-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const form = e.target;
  const data = collectForm();
  if (form.dataset.editId) {
    await updateEvent(form.dataset.editId, data);
  } else {
    await createEvent(data);
  }
  resetForm();
  loadEvents();
});

// keyword filter
 document.getElementById('filter-btn').addEventListener('click', () => {
  loadEvents();
 });

loadEvents();

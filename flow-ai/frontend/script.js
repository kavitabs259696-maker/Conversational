(() => {
  const $ = (selector) => document.querySelector(selector);
  const history = $('#history');
  const messages = $('#messages');
  const welcome = $('#welcome');
  const title = $('#title');
  const input = $('#message');
  let currentChatId = null;
  let sending = false;

  async function api(path, options = {}) {
    const response = await fetch(`/api${path}`, { headers: { 'Content-Type': 'application/json' }, ...options });
    const data = await response.json();
    if (!response.ok || data.success === false) throw new Error(data.error || 'Request failed.');
    return data;
  }

  function addMessage(role, content) {
    const node = document.createElement('div');
    node.className = `message ${role}`;
    node.textContent = content;
    messages.appendChild(node);
    messages.scrollTop = messages.scrollHeight;
  }

  function resetMessages() { messages.replaceChildren(welcome); welcome.hidden = false; }

  async function loadHistory() {
    const data = await api('/chats');
    history.replaceChildren();
    data.chats.forEach((chat) => {
      const item = document.createElement('li');
      item.className = chat.id === currentChatId ? 'active' : '';
      const label = document.createElement('span');
      label.textContent = chat.title;
      const remove = document.createElement('button');
      remove.type = 'button'; remove.textContent = 'Delete'; remove.title = 'Delete chat';
      remove.addEventListener('click', async (event) => { event.stopPropagation(); await deleteChat(chat.id); });
      item.append(label, remove); item.addEventListener('click', () => openChat(chat.id)); history.append(item);
    });
  }

  async function openChat(id) {
    const data = await api(`/chats/${id}`); currentChatId = id; title.textContent = data.chat.title;
    resetMessages(); welcome.hidden = true; data.chat.messages.forEach((message) => addMessage(message.role, message.content)); await loadHistory(); input.focus();
  }

  async function createChat() { const data = await api('/chats', { method: 'POST' }); currentChatId = data.chat.id; title.textContent = data.chat.title; resetMessages(); await loadHistory(); input.focus(); }

  async function deleteChat(id) {
    if (!window.confirm('Delete this conversation?')) return;
    await api(`/chats/${id}`, { method: 'DELETE' });
    if (currentChatId === id) { currentChatId = null; title.textContent = 'New conversation'; resetMessages(); }
    await loadHistory();
  }

  async function sendMessage(event) {
    event.preventDefault(); if (sending || !input.value.trim()) return;
    if (!currentChatId) await createChat();
    const text = input.value.trim(); input.value = ''; welcome.hidden = true; addMessage('user', text); sending = true;
    try { const data = await api(`/chats/${currentChatId}/messages`, { method: 'POST', body: JSON.stringify({ message: text }) }); addMessage('assistant', data.assistant_message.content); await openChat(currentChatId); }
    catch (error) { addMessage('assistant', error.message); }
    finally { sending = false; input.focus(); }
  }

  $('#new-chat').addEventListener('click', () => createChat().catch((error) => addMessage('assistant', error.message)));
  $('#composer').addEventListener('submit', sendMessage);
  document.querySelectorAll('input[name="theme"]').forEach((radio) => radio.addEventListener('change', (event) => document.body.classList.toggle('dark', event.target.value === 'dark')));
  $('#attach').addEventListener('click', () => $('#file').click());
  $('#file').addEventListener('change', (event) => { if (event.target.files[0]) input.value += `[Attached: ${event.target.files[0].name}] `; event.target.value = ''; input.focus(); });
  $('#mic').addEventListener('click', () => { const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition; if (!Recognition) return addMessage('assistant', 'Speech recognition is not supported in this browser.'); const recognition = new Recognition(); recognition.onresult = (event) => { input.value += `${event.results[0][0].transcript} `; input.focus(); }; recognition.start(); });
  loadHistory().catch((error) => addMessage('assistant', error.message));
})();

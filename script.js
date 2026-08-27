/**
 * script.js — Flow AI Frontend
 * Connects the existing UI to the Flask/Gemini backend.
 */

document.addEventListener('DOMContentLoaded', () => {

    // ── DOM references ──────────────────────────────────────────────────────
    const newChatBtn       = document.getElementById('new-chat-btn');
    const historyList      = document.getElementById('history-list');
    const chatTitle        = document.getElementById('chat-title');
    const messagesContainer= document.getElementById('messages-container');
    const welcomeArea      = document.getElementById('welcome-area');
    const chatInput        = document.getElementById('chat-input');
    const sendBtn          = document.getElementById('send-btn');
    const attachBtn        = document.getElementById('attach-btn');
    const fileInput        = document.getElementById('file-input');
    const micBtn           = document.getElementById('mic-btn');
    const themeRadios      = document.querySelectorAll('input[name="theme"]');

    // ── State ───────────────────────────────────────────────────────────────
    let currentChatId  = null;   // active chat ID (null = no chat yet)
    let isSending      = false;  // prevent double-send

    const API_BASE = '';         // Same origin — Flask serves on localhost:5000

    // ── Theme Switching ─────────────────────────────────────────────────────
    themeRadios.forEach(radio => {
        radio.addEventListener('change', (e) => {
            if (e.target.value === 'dark') {
                document.body.classList.replace('light-mode', 'dark-mode');
            } else {
                document.body.classList.replace('dark-mode', 'light-mode');
            }
        });
    });

    // ── Utility: Escape HTML (XSS protection) ──────────────────────────────
    function escapeHTML(str) {
        return str.replace(/[&<>'"]/g,
            tag => ({ '&':'&amp;','<':'&lt;','>':'&gt;',"'":'&#39;','"':'&quot;' }[tag] || tag)
        );
    }

    // ── Utility: Scroll to bottom ───────────────────────────────────────────
    function scrollToBottom() {
        const container = messagesContainer.parentElement;
        container.scrollTop = container.scrollHeight;
    }

    // ── Utility: Format AI markdown-ish text ────────────────────────────────
    function formatAIText(text) {
        // Code blocks
        text = text.replace(/```(\w*)\n?([\s\S]*?)```/g,
            (_, lang, code) => `<pre><code class="lang-${escapeHTML(lang)}">${escapeHTML(code.trim())}</code></pre>`
        );
        // Inline code
        text = text.replace(/`([^`]+)`/g,
            (_, code) => `<code>${escapeHTML(code)}</code>`
        );
        // Bold
        text = text.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
        // Italic
        text = text.replace(/\*(.+?)\*/g, '<em>$1</em>');
        // Newlines → <br>
        text = text.replace(/\n/g, '<br>');
        return text;
    }

    // ── Render a message bubble ─────────────────────────────────────────────
    function appendMessage(role, content) {
        const isUser = role === 'user';
        const div = document.createElement('div');
        div.className = `message ${isUser ? 'user-message' : 'ai-message'}`;

        if (isUser) {
            div.innerHTML = `
                <div class="message-content"><p>${escapeHTML(content)}</p></div>
                <div class="avatar user-avatar"><i class="fa-solid fa-user"></i></div>`;
        } else {
            div.innerHTML = `
                <div class="avatar ai-avatar"><div class="logo-icon small"></div></div>
                <div class="message-content">${formatAIText(content)}</div>`;
        }

        messagesContainer.appendChild(div);
        scrollToBottom();
        return div;
    }

    // ── Typing indicator ────────────────────────────────────────────────────
    function showTyping() {
        const div = document.createElement('div');
        div.className = 'message ai-message typing-indicator-msg';
        div.id = 'typing-indicator';
        div.innerHTML = `
            <div class="avatar ai-avatar"><div class="logo-icon small"></div></div>
            <div class="message-content typing-indicator">
                <span></span><span></span><span></span>
            </div>`;
        messagesContainer.appendChild(div);
        scrollToBottom();
    }

    function hideTyping() {
        const indicator = document.getElementById('typing-indicator');
        if (indicator) indicator.remove();
    }

    // ── Load history sidebar ────────────────────────────────────────────────
    async function loadHistorySidebar() {
        try {
            const res  = await fetch(`${API_BASE}/api/chats`);
            const data = await res.json();

            historyList.innerHTML = '';

            if (!data.success || data.chats.length === 0) return;

            data.chats.forEach(chat => {
                const li = document.createElement('li');
                li.className = 'history-item' + (chat.id === currentChatId ? ' active' : '');
                li.dataset.chatId = chat.id;
                li.innerHTML = `
                    <div class="history-title-row">
                        <span class="history-title-text">${escapeHTML(chat.title)}</span>
                        <button class="history-delete-btn" title="Delete chat" data-id="${chat.id}">
                            <i class="fa-solid fa-trash-can"></i>
                        </button>
                    </div>`;

                li.addEventListener('click', (e) => {
                    if (e.target.closest('.history-delete-btn')) return;
                    openChat(chat.id, chat.title);
                });

                li.querySelector('.history-delete-btn').addEventListener('click', async (e) => {
                    e.stopPropagation();
                    await deleteChat(chat.id);
                });

                historyList.appendChild(li);
            });
        } catch (err) {
            console.error('Failed to load chat history:', err);
        }
    }

    // ── Open a previous chat ────────────────────────────────────────────────
    async function openChat(chatId, title) {
        try {
            const res  = await fetch(`${API_BASE}/api/chats/${chatId}`);
            const data = await res.json();

            if (!data.success) {
                console.error('Failed to load chat:', data.error);
                return;
            }

            currentChatId = chatId;
            chatTitle.innerHTML = `${escapeHTML(data.chat.title)} <i class="fa-solid fa-chevron-down small-arrow"></i>`;

            welcomeArea.classList.add('hidden');
            messagesContainer.innerHTML = '';

            data.chat.messages.forEach(msg => {
                appendMessage(msg.role === 'user' ? 'user' : 'assistant', msg.content);
            });

            // Update sidebar active state
            document.querySelectorAll('.history-item').forEach(li => li.classList.remove('active'));
            const activeLi = historyList.querySelector(`[data-chat-id="${chatId}"]`);
            if (activeLi) activeLi.classList.add('active');

            chatInput.focus();
        } catch (err) {
            console.error('Error opening chat:', err);
        }
    }

    // ── New Chat ────────────────────────────────────────────────────────────
    newChatBtn.addEventListener('click', async () => {
        try {
            const res  = await fetch(`${API_BASE}/api/chats`, { method: 'POST' });
            const data = await res.json();

            if (!data.success) {
                console.error('Failed to create chat:', data.error);
                return;
            }

            currentChatId = data.chat.id;
            chatTitle.innerHTML = 'New Chat <i class="fa-solid fa-chevron-down small-arrow"></i>';
            messagesContainer.innerHTML = '';
            welcomeArea.classList.remove('hidden');

            // Clear active sidebar selection
            document.querySelectorAll('.history-item').forEach(li => li.classList.remove('active'));

            await loadHistorySidebar();
            chatInput.focus();
        } catch (err) {
            console.error('Error creating new chat:', err);
        }
    });

    // ── Send Message ────────────────────────────────────────────────────────
    const sendMessage = async () => {
        if (isSending) return;

        const text = chatInput.value.trim();
        if (!text) return;

        // Ensure we have a chat session
        if (!currentChatId) {
            try {
                const res  = await fetch(`${API_BASE}/api/chats`, { method: 'POST' });
                const data = await res.json();
                if (!data.success) {
                    showError('Could not start a new chat. Please try again.');
                    return;
                }
                currentChatId = data.chat.id;
            } catch (err) {
                showError('Network error. Is the Flask server running?');
                return;
            }
        }

        isSending = true;
        sendBtn.disabled = true;

        // Hide welcome screen
        welcomeArea.classList.add('hidden');

        // Show user message immediately
        appendMessage('user', text);
        chatInput.value = '';
        chatInput.focus();

        // Show typing indicator
        showTyping();

        try {
            const res = await fetch(`${API_BASE}/api/chats/${currentChatId}/messages`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ message: text }),
            });
            const data = await res.json();

            hideTyping();

            if (data.success) {
                appendMessage('assistant', data.assistant_message.content);

                // Update chat title in header and sidebar
                await loadHistorySidebar();
                const chatData = await fetch(`${API_BASE}/api/chats/${currentChatId}`).then(r => r.json());
                if (chatData.success) {
                    chatTitle.innerHTML = `${escapeHTML(chatData.chat.title)} <i class="fa-solid fa-chevron-down small-arrow"></i>`;
                }
            } else {
                showError(data.error || 'Something went wrong.');
            }
        } catch (err) {
            hideTyping();
            console.error('Send message error:', err);
            showError('Network error. Is the Flask server running on port 5000?');
        } finally {
            isSending = false;
            sendBtn.disabled = false;
        }
    };

    // ── Error message in chat ───────────────────────────────────────────────
    function showError(msg) {
        const div = document.createElement('div');
        div.className = 'message ai-message error-message';
        div.innerHTML = `
            <div class="avatar ai-avatar"><div class="logo-icon small"></div></div>
            <div class="message-content error-text">
                <i class="fa-solid fa-circle-exclamation"></i> ${escapeHTML(msg)}
            </div>`;
        messagesContainer.appendChild(div);
        scrollToBottom();
    }

    // ── Delete Chat ─────────────────────────────────────────────────────────
    async function deleteChat(chatId) {
        if (!confirm('Delete this conversation? This cannot be undone.')) return;

        try {
            const res  = await fetch(`${API_BASE}/api/chats/${chatId}`, { method: 'DELETE' });
            const data = await res.json();

            if (data.success) {
                if (currentChatId === chatId) {
                    // Reset UI
                    currentChatId = null;
                    messagesContainer.innerHTML = '';
                    welcomeArea.classList.remove('hidden');
                    chatTitle.innerHTML = 'New Chat <i class="fa-solid fa-chevron-down small-arrow"></i>';
                }
                await loadHistorySidebar();
            }
        } catch (err) {
            console.error('Delete chat error:', err);
        }
    }

    // ── Send on click / Enter ───────────────────────────────────────────────
    sendBtn.addEventListener('click', sendMessage);
    chatInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });

    // ── File attachment ─────────────────────────────────────────────────────
    attachBtn.addEventListener('click', () => fileInput.click());
    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            chatInput.value += `[Attached: ${e.target.files[0].name}] `;
            chatInput.focus();
        }
        fileInput.value = '';
    });

    // ── Microphone (Web Speech API) ─────────────────────────────────────────
    micBtn.addEventListener('click', () => {
        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (!SpeechRecognition) {
            showError('Speech recognition is not supported in this browser.');
            return;
        }

        const recognition = new SpeechRecognition();
        recognition.continuous = false;
        recognition.interimResults = false;
        micBtn.classList.add('listening');

        recognition.onresult = (event) => {
            chatInput.value += event.results[0][0].transcript + ' ';
            chatInput.focus();
        };
        recognition.onerror  = () => micBtn.classList.remove('listening');
        recognition.onend    = () => micBtn.classList.remove('listening');
        recognition.start();
    });

    // ── Bootstrap: load history on page load ───────────────────────────────
    loadHistorySidebar();
});

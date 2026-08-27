document.addEventListener('DOMContentLoaded', () => {
    const newChatBtn = document.querySelector('.new-chat-btn');
    const welcomeArea = document.getElementById('welcome-area');
    const messagesContainer = document.getElementById('messages');
    const chatTitle = document.getElementById('chat-title');
    const chatInput = document.getElementById('chat-input');
    const sendBtn = document.getElementById('send-btn');
    const attachBtn = document.getElementById('attach-btn');
    const fileInput = document.getElementById('file-input');
    const micBtn = document.getElementById('mic-btn');
    const historyItems = document.querySelectorAll('.history-item');
    const themeOptions = document.querySelectorAll('.theme-option');
    const chatScrollContainer = document.getElementById('chat-container');

    // New Chat
    newChatBtn.addEventListener('click', () => {
        messagesContainer.innerHTML = '';
        welcomeArea.classList.remove('hidden');
        chatTitle.textContent = 'New Chat';
        
        historyItems.forEach(item => item.classList.remove('active'));
        
        chatInput.focus();
    });

    // History Items
    historyItems.forEach(item => {
        item.addEventListener('click', () => {
            historyItems.forEach(i => i.classList.remove('active'));
            item.classList.add('active');
            
            const titleRow = item.querySelector('.history-title-row').textContent;
            const title = titleRow.split(' - ')[0]; // Extract just the title part
            chatTitle.textContent = title;
            
            welcomeArea.classList.add('hidden');
            
            // Demo content for history click
            messagesContainer.innerHTML = `
                <div class="message user-message">
                    <div class="message-content">Show me the ${title} history.</div>
                    <div class="avatar user-avatar">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path><circle cx="12" cy="7" r="4"></circle></svg>
                    </div>
                </div>
                <div class="message ai-message">
                    <div class="avatar ai-avatar">
                        <svg class="ai-avatar-logo" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                            <path d="M7 4V20M7 4C11.5 4 15 6 15 10C15 12 13 13.5 11 14M7 4H15M7 14H12" stroke="#4da3ff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
                        </svg>
                    </div>
                    <div class="message-content">Here is the history for ${title}. How would you like to proceed?</div>
                </div>
            `;
        });
    });

    // Send Message
    const sendMessage = () => {
        const text = chatInput.value.trim();
        if (!text) return;

        welcomeArea.classList.add('hidden');

        const userMsgHTML = `
            <div class="message user-message">
                <div class="message-content">${escapeHTML(text)}</div>
                <div class="avatar user-avatar">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path><circle cx="12" cy="7" r="4"></circle></svg>
                </div>
            </div>
        `;
        messagesContainer.insertAdjacentHTML('beforeend', userMsgHTML);
        
        chatInput.value = '';
        scrollToBottom();

        setTimeout(() => {
            const aiMsgHTML = `
                <div class="message ai-message">
                    <div class="avatar ai-avatar">
                        <svg class="ai-avatar-logo" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                            <path d="M7 4V20M7 4C11.5 4 15 6 15 10C15 12 13 13.5 11 14M7 4H15M7 14H12" stroke="#4da3ff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
                        </svg>
                    </div>
                    <div class="message-content">I understand you are saying: "${escapeHTML(text)}". As a local demo, I am ready to assist you further.</div>
                </div>
            `;
            messagesContainer.insertAdjacentHTML('beforeend', aiMsgHTML);
            scrollToBottom();
        }, 1000);
    };

    sendBtn.addEventListener('click', sendMessage);
    chatInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            sendMessage();
        }
    });

    // Attachment
    attachBtn.addEventListener('click', () => {
        fileInput.click();
    });

    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            chatInput.value += ` [Attached: ${e.target.files[0].name}] `;
            chatInput.focus();
        }
    });

    // Microphone (Web Speech API)
    micBtn.addEventListener('click', () => {
        if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            const recognition = new SpeechRecognition();
            
            micBtn.style.color = 'red';
            
            recognition.onresult = (event) => {
                const transcript = event.results[0][0].transcript;
                chatInput.value += transcript;
                micBtn.style.color = '';
            };
            
            recognition.onerror = () => {
                micBtn.style.color = '';
                alert('Microphone error or not allowed.');
            };
            
            recognition.onend = () => {
                micBtn.style.color = '';
            };
            
            recognition.start();
        } else {
            alert('Speech recognition is not supported in this browser.');
        }
    });

    // Theme Toggle custom logic
    themeOptions.forEach(option => {
        option.addEventListener('click', () => {
            const radio = option.querySelector('input[type="radio"]');
            radio.checked = true;
            
            themeOptions.forEach(opt => {
                opt.classList.remove('active-theme');
                opt.querySelector('.checkbox').classList.remove('checked');
            });
            
            option.classList.add('active-theme');
            option.querySelector('.checkbox').classList.add('checked');
            
            if (radio.value === 'dark') {
                document.body.setAttribute('data-theme', 'dark');
            } else {
                document.body.removeAttribute('data-theme');
            }
        });
    });

    // Helpers
    function scrollToBottom() {
        chatScrollContainer.scrollTop = chatScrollContainer.scrollHeight;
    }

    function escapeHTML(str) {
        const div = document.createElement('div');
        div.textContent = str;
        return div.innerHTML;
    }
});

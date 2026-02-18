document.addEventListener('DOMContentLoaded', function () {
    const messagesDiv = document.getElementById('chat-messages');
    const form = document.getElementById('chat-form');
    const input = document.getElementById('chat-input');
    const warning = document.getElementById('phone-warning');
    const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]')?.value;

    let lastId = 0;

    const PHONE_RE = /(\+?\d[\d\s\-()]{6,}\d)/;

    function escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    function renderMessage(msg) {
        const bubble = document.createElement('div');
        bubble.className = 'chat-bubble ' + (msg.is_mine ? 'chat-bubble-mine' : 'chat-bubble-other');

        let html = '';
        if (!msg.is_mine) {
            html += '<div style="font-size:.75rem; font-weight:600; margin-bottom:.15rem;">' + escapeHtml(msg.sender) + '</div>';
        }
        if (msg.text) {
            html += '<div>' + escapeHtml(msg.text) + '</div>';
        }
        if (msg.file) {
            html += '<div style="margin-top:.25rem;"><a href="' + msg.file + '" target="_blank" style="color:inherit; text-decoration:underline;">Прикреплённый файл</a></div>';
        }
        html += '<div class="meta">' + msg.timestamp + '</div>';

        bubble.innerHTML = html;
        return bubble;
    }

    function fetchMessages() {
        fetch('/order/' + ORDER_ID + '/messages/?after=' + lastId)
            .then(r => r.json())
            .then(data => {
                if (data.messages && data.messages.length) {
                    data.messages.forEach(function (msg) {
                        messagesDiv.appendChild(renderMessage(msg));
                        if (msg.id > lastId) lastId = msg.id;
                    });
                    messagesDiv.scrollTop = messagesDiv.scrollHeight;
                }
            })
            .catch(function () {});
    }

    if (form) {
        form.addEventListener('submit', function (e) {
            e.preventDefault();
            const text = input.value.trim();
            if (!text) return;

            const formData = new FormData();
            formData.append('text', text);
            formData.append('csrfmiddlewaretoken', csrfToken);

            fetch('/order/' + ORDER_ID + '/messages/', {
                method: 'POST',
                body: formData,
            })
                .then(r => r.json())
                .then(data => {
                    if (data.id) {
                        messagesDiv.appendChild(renderMessage(data));
                        messagesDiv.scrollTop = messagesDiv.scrollHeight;
                        if (data.id > lastId) lastId = data.id;
                    }
                    input.value = '';
                    if (warning) warning.style.display = 'none';
                })
                .catch(function () {});
        });

        if (input) {
            input.addEventListener('input', function () {
                if (warning) {
                    warning.style.display = PHONE_RE.test(input.value) ? 'block' : 'none';
                }
            });
        }
    }

    fetchMessages();
    setInterval(fetchMessages, 4000);
});

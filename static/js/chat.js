(function () {
    "use strict";

    var CHAT = window.JRRChat = {};

    function csrfToken() {
        var match = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/);
        return match ? match[1] : "";
    }

    function el(id) {
        return document.getElementById(id);
    }

    function esc(text) {
        var div = document.createElement("div");
        div.textContent = text;
        return div.innerHTML;
    }

    function initials(name) {
        var parts = name.trim().split(/\s+/).filter(Boolean);
        if (!parts.length) return "?";
        return (parts[0][0] + (parts.length > 1 ? parts[parts.length - 1][0] : "")).toUpperCase();
    }

    CHAT.init = function (opts) {
        var root = el(opts.rootId);
        if (!root) return;

        var orderId = opts.orderId;
        var currentUserId = opts.currentUserId;
        var currentChannel = opts.defaultChannel || "client";
        var channels = opts.channels || ["client"];
        var messagesEl = root.querySelector(".chat-messages");
        var textarea = root.querySelector(".chat-input textarea");
        var sendBtn = root.querySelector(".chat-send");
        var state = {};
        var seen = {};
        var pollTimer = null;

        channels.forEach(function (ch) {
            state[ch] = { loaded: false };
        });

        function switchChannel(channel) {
            if (channels.indexOf(channel) === -1) return;
            currentChannel = channel;
            root.querySelectorAll(".chat-tab").forEach(function (tab) {
                var active = tab.getAttribute("data-channel") === channel;
                tab.classList.toggle("active", active);
            });
            if (!state[channel].loaded) {
                loadThread(channel);
            } else {
                renderThread(channel);
            }
        }

        function renderThread(channel) {
            var msgs = state[channel].messages || [];
            messagesEl.innerHTML = "";
            if (!msgs.length) {
                messagesEl.innerHTML =
                    '<div class="chat-empty"><i class="fas fa-comments"></i>' +
                    '<span>' + (channel === "staff" ? "No internal staff messages yet." : "No client messages yet.") + "</span></div>";
                return;
            }
            var lastDay = "";
            var frag = document.createDocumentFragment();
            msgs.forEach(function (m) {
                var day = m.created_at.slice(0, 6);
                if (day !== lastDay) {
                    lastDay = day;
                    var d = document.createElement("div");
                    d.className = "chat-day";
                    d.textContent = m.created_at;
                    frag.appendChild(d);
                }
                frag.appendChild(buildMessage(m));
            });
            messagesEl.appendChild(frag);
            messagesEl.scrollTop = messagesEl.scrollHeight;
        }

        function buildMessage(m) {
            var wrap = document.createElement("div");
            wrap.className = "chat-msg" + (m.is_own ? " own" : "");
            wrap.dataset.msgId = m.id;

            var avatar = document.createElement("div");
            avatar.className = "chat-msg-avatar";
            avatar.textContent = m.initials;

            var bubble = document.createElement("div");
            bubble.className = "chat-msg-bubble";

            var meta = document.createElement("div");
            meta.className = "chat-msg-meta";

            var name = document.createElement("span");
            name.className = "chat-msg-name";
            name.textContent = m.sender;

            var time = document.createElement("span");
            time.className = "chat-msg-time";
            time.textContent = m.created_at;

            meta.appendChild(name);
            meta.appendChild(time);

            var text = document.createElement("div");
            text.className = "chat-msg-text";
            text.textContent = m.body;

            bubble.appendChild(meta);
            bubble.appendChild(text);

            wrap.appendChild(avatar);
            wrap.appendChild(bubble);
            return wrap;
        }

        function loadThread(channel) {
            fetch("/orders/messages/" + orderId + "/?channel=" + channel, {
                headers: { "X-Requested-With": "XMLHttpRequest" },
            })
                .then(function (r) { return r.json(); })
                .then(function (data) {
                    if (!data.ok) return;
                    state[channel].messages = data.messages;
                    state[channel].loaded = true;
                    data.messages.forEach(function (m) { seen[m.id] = true; });
                    if (currentChannel === channel) renderThread(channel);
                    clearBadge(channel);
                })
                .catch(function () {});
        }

        function poll() {
            if (document.hidden) return;
            var active = channels.filter(function (ch) { return state[ch].loaded; });
            active.forEach(function (ch) {
                fetch("/orders/messages/" + orderId + "/?channel=" + ch, {
                    headers: { "X-Requested-With": "XMLHttpRequest" },
                })
                    .then(function (r) { return r.json(); })
                    .then(function (data) {
                        if (!data.ok) return;
                        var hadUnseen = false;
                        data.messages.forEach(function (m) {
                            if (!seen[m.id] && m.sender_id !== currentUserId) hadUnseen = true;
                            seen[m.id] = true;
                        });
                        var channelVisible = currentChannel === ch;
                        var ownBottom = messagesEl.scrollHeight - messagesEl.scrollTop - messagesEl.clientHeight < 60;
                        if (channelVisible) {
                            var prevCount = (state[ch].messages || []).length;
                            state[ch].messages = data.messages;
                            renderThread(ch);
                            if (prevCount < data.messages.length && ownBottom) {
                                messagesEl.scrollTop = messagesEl.scrollHeight;
                            }
                        } else {
                            state[ch].messages = data.messages;
                            if (hadUnseen) showBadge(ch);
                        }
                    })
                    .catch(function () {});
            });
        }

        function showBadge(channel) {
            var tab = root.querySelector('.chat-tab[data-channel="' + channel + '"]');
            if (tab) {
                tab.querySelector(".chat-tab-badge").textContent = "•";
                tab.querySelector(".chat-tab-badge").style.display = "inline-flex";
            }
        }

        function clearBadge(channel) {
            var tab = root.querySelector('.chat-tab[data-channel="' + channel + '"]');
            if (tab) {
                tab.querySelector(".chat-tab-badge").style.display = "none";
            }
        }

        function sendMessage() {
            var body = textarea.value.trim();
            if (!body) return;
            sendBtn.disabled = true;
            var form = new URLSearchParams();
            form.append("channel", currentChannel);
            form.append("body", body);
            fetch("/orders/messages/" + orderId + "/send/", {
                method: "POST",
                headers: {
                    "Content-Type": "application/x-www-form-urlencoded",
                    "X-CSRFToken": csrfToken(),
                    "X-Requested-With": "XMLHttpRequest",
                },
                body: form.toString(),
            })
                .then(function (r) { return r.json(); })
                .then(function (data) {
                    if (data.ok) {
                        textarea.value = "";
                        textarea.style.height = "";
                        seen[data.message.id] = true;
                        state[currentChannel].messages.push(data.message);
                        renderThread(currentChannel);
                    }
                })
                .catch(function () {})
                .finally(function () { sendBtn.disabled = false; });
        }

        textarea.addEventListener("keydown", function (e) {
            if (e.key === "Enter" && !e.shiftKey) {
                e.preventDefault();
                sendMessage();
            }
        });
        sendBtn.addEventListener("click", sendMessage);

        root.querySelectorAll(".chat-tab").forEach(function (tab) {
            tab.addEventListener("click", function () {
                switchChannel(tab.getAttribute("data-channel"));
            });
        });

        switchChannel(currentChannel);
        pollTimer = setInterval(poll, 4000);
        document.addEventListener("visibilitychange", function () {
            if (!document.hidden) poll();
        });
    };
})();

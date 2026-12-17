
const chatMessages = document.getElementById("chat-messages");
const typingIndicator = document.getElementById("typing-indicator");
const messageInput = document.getElementById("message-input");
const sendButton = document.getElementById("send-button");
const newChatButton = document.getElementById("new-chat-button");

export function scrollChat() {
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

export function addMessage(content, sender) {
    const message = document.createElement("div");

    message.classList.add("message");

    if (sender === "user") {
        message.classList.add("user-message");
    } else {
        message.classList.add("bot-message");
    }

    message.textContent = content;

    chatMessages.appendChild(message);

    scrollChat();
}

export function clearChat() {
    chatMessages.innerHTML = "";
}

export function showTyping() {
    typingIndicator.classList.remove("hidden");

    scrollChat();
}

export function hideTyping() {
    typingIndicator.classList.add("hidden");
}

export function setSending(isSending) {
    messageInput.disabled = isSending;
    sendButton.disabled = isSending;
    newChatButton.disabled = isSending;
}

export function delay(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
}

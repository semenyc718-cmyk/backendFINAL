import { API_URL, getResponseData } from "./api.js";

import {
    addMessage,
    clearChat,
    showTyping,
    hideTyping,
    setSending,
    delay
} from "./ui.js";

const loginSection = document.getElementById("login-section");
const chatContainer = document.getElementById("chat-container");
const helpSection = document.getElementById("help-section");

const authForm = document.getElementById("auth-form");
const authTitle = document.getElementById("auth-title");
const authDescription = document.getElementById("auth-description");
const authButton = document.getElementById("auth-button");
const authError = document.getElementById("auth-error");

const authSwitchText = document.getElementById("auth-switch-text");
const authSwitchButton = document.getElementById("auth-switch-button");

const usernameInput = document.getElementById("username");
const emailField = document.getElementById("email-field");
const emailInput = document.getElementById("email");
const passwordInput = document.getElementById("password");

const messageForm = document.getElementById("message-form");
const messageInput = document.getElementById("message-input");
const chatError = document.getElementById("chat-error");

const newChatButton = document.getElementById("new-chat-button");
const logoutButton = document.getElementById("logout-button");

let isRegister = false;

// При входе поле email отключено
emailInput.disabled = true;

let token = localStorage.getItem("bookhelp_token");
let sessionId = localStorage.getItem("bookhelp_session");

// Заголовки для авторизованных запросов
function getHeaders() {
    return {
        "Content-Type": "application/json",
        "Authorization": `Bearer ${token}`
    };
}

// Отображение чата
function showChat() {
    loginSection.classList.add("hidden");
    chatContainer.classList.remove("hidden");
    helpSection.classList.remove("hidden");

    messageInput.focus();
}

// Отображение формы авторизации
function showLogin() {
    loginSection.classList.remove("hidden");
    chatContainer.classList.add("hidden");
    helpSection.classList.add("hidden");
}

// Приветственное сообщение
function showWelcome() {
    addMessage(
        "Здравствуйте! Я BookHelp — помощник книжного магазина. Чем могу помочь?",
        "bot"
    );
}

// Выход из аккаунта
function logout() {
    localStorage.removeItem("bookhelp_token");
    localStorage.removeItem("bookhelp_session");

    token = null;
    sessionId = null;

    clearChat();
    hideTyping();

    authForm.reset();

    authError.textContent = "";
    chatError.textContent = "";

    showLogin();
}

// Переключение между регистрацией и авторизацией
authSwitchButton.addEventListener("click", () => {
    isRegister = !isRegister;

    authError.textContent = "";

    if (isRegister) {
        authTitle.textContent = "Регистрация в BookHelp";

        authDescription.textContent =
            "Создайте аккаунт для общения с поддержкой.";

        authButton.textContent = "Зарегистрироваться";
        authSwitchText.textContent = "Уже есть аккаунт?";
        authSwitchButton.textContent = "Войти";

        emailField.classList.remove("hidden");

        emailInput.disabled = false;
        emailInput.required = true;

        passwordInput.autocomplete = "new-password";
    } else {
        authTitle.textContent = "Вход в BookHelp";

        authDescription.textContent =
            "Войдите, чтобы начать общение с поддержкой.";

        authButton.textContent = "Войти";
        authSwitchText.textContent = "Нет аккаунта?";
        authSwitchButton.textContent = "Зарегистрироваться";

        emailField.classList.add("hidden");

        emailInput.required = false;
        emailInput.disabled = true;
        emailInput.value = "";

        passwordInput.autocomplete = "current-password";
    }
});

// Создание новой чат-сессии
async function createSession() {
    const response = await fetch(`${API_URL}/chat/session`, {
        method: "POST",
        headers: getHeaders()
    });

    if (response.status === 401) {
        logout();
        return;
    }

    const data = await getResponseData(response);

    sessionId = data.id;

    localStorage.setItem("bookhelp_session", sessionId);

    clearChat();
    showWelcome();
}

// Загрузка истории переписки
async function loadHistory() {
    const response = await fetch(
        `${API_URL}/chat/history/${sessionId}`,
        {
            method: "GET",
            headers: getHeaders()
        }
    );

    if (response.status === 401) {
        logout();
        return;
    }

    if (response.status === 404) {
        await createSession();
        return;
    }

    const data = await getResponseData(response);

    clearChat();
    showWelcome();

    for (const message of data.messages) {
        addMessage(message.content, message.sender);
    }
}

// Открытие чата
async function startChat() {
    showChat();

    if (sessionId) {
        await loadHistory();
    } else {
        await createSession();
    }
}

// Регистрация и авторизация пользователя
authForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    authError.textContent = "";

    const username = usernameInput.value.trim();
    const email = emailInput.value.trim();
    const password = passwordInput.value;

    if (username.length < 3) {
        authError.textContent =
            "Имя пользователя должно содержать минимум 3 символа.";

        return;
    }

    if (password.length < 8) {
        authError.textContent =
            "Пароль должен содержать минимум 8 символов.";

        return;
    }

    authButton.disabled = true;
    authSwitchButton.disabled = true;

    try {
        if (isRegister) {
            const registerResponse = await fetch(
                `${API_URL}/auth/register`,
                {
                    method: "POST",

                    headers: {
                        "Content-Type": "application/json"
                    },

                    body: JSON.stringify({
                        username,
                        email,
                        password
                    })
                }
            );

            await getResponseData(registerResponse);
        }

        const loginResponse = await fetch(
            `${API_URL}/auth/login`,
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    username,
                    password
                })
            }
        );

        const data = await getResponseData(loginResponse);

        token = data.access_token;

        localStorage.setItem("bookhelp_token", token);
        localStorage.removeItem("bookhelp_session");

        sessionId = null;

        authForm.reset();

        await startChat();
    } catch (error) {
        if (token) {
            logout();
        }

        authError.textContent = error.message;
    } finally {
        authButton.disabled = false;
        authSwitchButton.disabled = false;
    }
});

// Отправка сообщения
messageForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    if (messageInput.disabled) {
        return;
    }

    chatError.textContent = "";

    const content = messageInput.value.trim();

    if (!content) {
        chatError.textContent = "Введите сообщение.";
        return;
    }

    if (content.length > 2000) {
        chatError.textContent =
            "Сообщение не должно превышать 2000 символов.";

        return;
    }

    if (!sessionId) {
        chatError.textContent = "Не удалось открыть чат.";
        return;
    }

    addMessage(content, "user");

    messageInput.value = "";

    setSending(true);
    logoutButton.disabled = true;

    showTyping();

    try {
        const response = await fetch(
            `${API_URL}/chat/message`,
            {
                method: "POST",
                headers: getHeaders(),

                body: JSON.stringify({
                    session_id: Number(sessionId),
                    content
                })
            }
        );

        if (response.status === 401) {
            logout();
            return;
        }

        const data = await getResponseData(response);

        await delay(2000);

        hideTyping();

        addMessage(data.content, "bot");
    } catch (error) {
        chatError.textContent = error.message;

        try {
            await loadHistory();
        } catch {
            clearChat();
            showWelcome();
        }

        messageInput.value = content;
    } finally {
        hideTyping();

        setSending(false);

        logoutButton.disabled = false;

        messageInput.focus();
    }
});

// Очистка чата и создание новой сессии
newChatButton.addEventListener("click", async () => {
    chatError.textContent = "";

    setSending(true);
    logoutButton.disabled = true;

    try {
        await createSession();
    } catch (error) {
        chatError.textContent = error.message;
    } finally {
        setSending(false);

        logoutButton.disabled = false;

        messageInput.focus();
    }
});

// Выход из аккаунта
logoutButton.addEventListener("click", logout);

// Восстановление чата при загрузке страницы
async function init() {
    if (token) {
        try {
            await startChat();
        } catch (error) {
            chatError.textContent = error.message;
        }
    } else {
        showLogin();
    }
}

init();
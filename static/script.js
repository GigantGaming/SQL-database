
const username = document.getElementById("username");
const onlineCount = document.getElementById("online-count");
const messages = document.getElementById("messages");
const form = document.getElementById("chat-form");
const input = document.getElementById("message-input");

let myName = "";

const socket = io({
    reconnection: true,
    reconnectionAttempts: Infinity,
    reconnectionDelay: 1000,
    timeout: 20000
});

socket.on("connect", () => {
    console.log("CONNECTED:", socket.id);
});

socket.on("welcome", (data) => {
    myName = data.username;
    username.textContent = data.username;
});

socket.on("online_count", (data) => {
    onlineCount.textContent = data.count;
});

socket.on("connect_error", (error) => {
    console.error("SOCKET ERROR:", error.message);
    username.textContent = "Connection failed";
});

socket.on("disconnect", (reason) => {
    console.log("Disconnected:", reason);
    username.textContent = "Reconnecting...";
});

function addMessage(text, className) {
    const div = document.createElement("div");
    div.className = className;
    div.textContent = text;
    messages.appendChild(div);
    messages.scrollTop = messages.scrollHeight;
}

socket.on("system_message", (data) => {
    addMessage(data.message, "system-message");
});

socket.on("chat_message", (data) => {
    const box = document.createElement("div");
    box.className = "message";

    if (data.username === myName) {
        box.classList.add("mine");
    }

    const name = document.createElement("div");
    name.className = "name";
    name.textContent = data.username;

    const text = document.createElement("div");
    text.className = "text";
    text.textContent = data.message;

    const time = document.createElement("div");
    time.className = "time";
    time.textContent = data.time;

    box.append(name, text, time);
    messages.appendChild(box);

    messages.scrollTop = messages.scrollHeight;
});

socket.on("error_message", (data) => {
    alert(data.message);
});

form.addEventListener("submit", (event) => {
    event.preventDefault();

    const message = input.value.trim();

    if (!message || !socket.connected) return;

    socket.emit("send_message", { message });
    input.value = "";
});

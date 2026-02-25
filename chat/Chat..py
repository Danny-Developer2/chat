from flask import Flask, render_template_string
from flask_socketio import SocketIO, emit

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret!'
socketio = SocketIO(app, cors_allowed_origins="*")

html = """
<!DOCTYPE html>
<html>
<head>
    <title>BlueChat</title>
    <script src="https://cdn.socket.io/4.5.4/socket.io.min.js"></script>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        body {
            margin: 0;
            font-family: Arial, sans-serif;
            background: #1e2a38;
        }

        .chat-container {
            display: flex;
            flex-direction: column;
            height: 100vh;
            max-width: 700px;
            margin: auto;
            background: #2f3e52;
        }

        .header {
            background: #1b2635;
            color: #4da3ff;
            padding: 15px;
            font-size: 18px;
            display: flex;
            flex-direction: column;
        }

        .status {
            font-size: 12px;
            color: #9ecbff;
        }

        .messages {
            flex: 1;
            padding: 15px;
            overflow-y: auto;
            display: flex;
            flex-direction: column;
        }

        .message {
            max-width: 75%;
            padding: 10px;
            margin-bottom: 10px;
            border-radius: 10px;
            font-size: 14px;
            word-wrap: break-word;
        }

        .sent {
            align-self: flex-end;
            background: #4da3ff;
            color: white;
        }

        .received {
            align-self: flex-start;
            background: #3b4d63;
            color: white;
        }

        .time {
            font-size: 10px;
            opacity: 0.7;
            text-align: right;
            margin-top: 5px;
        }

        .typing {
            font-size: 12px;
            color: #9ecbff;
            padding-left: 10px;
        }

        .input-container {
            display: flex;
            padding: 10px;
            background: #1b2635;
        }

        input {
            flex: 1;
            padding: 10px;
            border-radius: 20px;
            border: none;
            outline: none;
        }

        button {
            margin-left: 8px;
            padding: 10px 15px;
            border: none;
            border-radius: 20px;
            background: #4da3ff;
            color: white;
            cursor: pointer;
        }

        .clear-btn {
            background: #ff4d6d;
        }

        @media (max-width: 600px) {
            .chat-container {
                max-width: 100%;
            }
        }
    </style>
</head>
<body>

<div class="chat-container">
    <div class="header">
        BlueChat 💙
        <div class="status" id="status">Conectando...</div>
        <input id="username" placeholder="Tu nombre"
        style="margin-top:8px; padding:6px; border-radius:5px; border:none;">
    </div>

    <div class="messages" id="messages"></div>
    <div class="typing" id="typing"></div>

    <div class="input-container">
        <input id="message" placeholder="Escribe un mensaje..."
        onkeypress="handleKey(event)"
        oninput="sendTyping()">
        <button onclick="sendMessage()">Enviar</button>
        <button class="clear-btn" onclick="clearChat()">Borrar</button>
    </div>
</div>

<script>
    var socket = io(window.location.origin, { transports: ["websocket"] });
    var myUsername = "";
    var storageKey = "bluechat_messages";
    var typingTimeout;

    window.onload = function() {
        loadMessages();
    };

    socket.on("connect", function() {
        document.getElementById("status").innerText = "Usuario activo 🟢";
    });

    socket.on("disconnect", function() {
        document.getElementById("status").innerText = "Desconectado 🔴";
    });

    function handleKey(event) {
        if (event.key === "Enter") sendMessage();
    }

    function sendMessage() {
        var messageInput = document.getElementById("message");
        var usernameInput = document.getElementById("username");

        if (!usernameInput.value) {
            alert("Escribe tu nombre primero");
            return;
        }

        myUsername = usernameInput.value;

        if (messageInput.value.trim() !== "") {
            socket.emit("chat_message", {
                user: myUsername,
                message: messageInput.value
            });
            messageInput.value = "";
        }
    }

    socket.on("chat_message", function(data) {
        addMessageToUI(data);
        saveMessage(data);
    });

    function addMessageToUI(data) {
        var messagesDiv = document.getElementById("messages");
        var messageDiv = document.createElement("div");

        var isMe = data.user === myUsername;
        messageDiv.classList.add("message", isMe ? "sent" : "received");

        var now = new Date();
        var time = now.getHours().toString().padStart(2,'0') + ":" +
                   now.getMinutes().toString().padStart(2,'0');

        messageDiv.innerHTML = "<strong>" + data.user + "</strong><br>" +
                               data.message +
                               "<div class='time'>" + time + "</div>";

        messagesDiv.appendChild(messageDiv);
        messagesDiv.scrollTop = messagesDiv.scrollHeight;
    }

    function saveMessage(data) {
        let messages = JSON.parse(localStorage.getItem(storageKey)) || [];
        messages.push(data);
        localStorage.setItem(storageKey, JSON.stringify(messages));
    }

    function loadMessages() {
        let messages = JSON.parse(localStorage.getItem(storageKey)) || [];
        messages.forEach(msg => addMessageToUI(msg));
    }

    function clearChat() {
        if (confirm("¿Seguro que quieres borrar la conversación actual?")) {
            localStorage.removeItem(storageKey);
            document.getElementById("messages").innerHTML = "";
        }
    }

    function sendTyping() {
        socket.emit("typing", { user: document.getElementById("username").value });
    }

    socket.on("typing", function(data) {
        if (data.user !== myUsername) {
            document.getElementById("typing").innerText = data.user + " está escribiendo...";
            clearTimeout(typingTimeout);
            typingTimeout = setTimeout(() => {
                document.getElementById("typing").innerText = "";
            }, 1500);
        }
    });
</script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(html)

@socketio.on("chat_message")
def handle_chat(data):
    emit("chat_message", data, broadcast=True)

@socketio.on("typing")
def handle_typing(data):
    emit("typing", data, broadcast=True)

#if __name__ == "__main__":
#    socketio.run(app, host="0.0.0.0", port=8080, allow_unsafe_werkzeug=True)


import os

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    socketio.run(
        app,
        host="0.0.0.0",
        port=port
    )
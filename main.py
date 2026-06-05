from flask import Flask, render_template_string, request, redirect, jsonify
from flask_socketio import SocketIO, emit

app = Flask(__name__)
app.config['SECRET_KEY'] = 'abesam_secret_key_2026!'
socketio = SocketIO(app)

watumiaji_db = {}  
ujumbe_db = []     

UKURASA_ABESAM = """
<!DOCTYPE html>
<html>
<head>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ABESAMchat</title>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/socketio/4.0.1/socketio.js"></script>
    <style>
        body { font-family: 'Segoe UI', Arial, sans-serif; margin: 0; background: #0a192f; display: flex; justify-content: center; }
        .app-container { width: 100%; max-width: 500px; height: 100vh; background: #172a45; display: flex; flex-direction: column; box-shadow: 0 0 20px rgba(0,0,0,0.5); }
        .header { background: #020c1b; color: #64ffda; padding: 15px; font-size: 20px; font-weight: bold; display: flex; justify-content: space-between; align-items: center; border-bottom: 2px solid #172a45; }
        .screen { padding: 20px; display: flex; flex-direction: column; gap: 15px; flex: 1; overflow-y: auto; }
        input, select { padding: 12px; border-radius: 8px; border: 1px solid #233554; font-size: 16px; width: 100%; box-sizing: border-box; background: #0a192f; color: white; }
        button { padding: 12px; border-radius: 8px; border: none; font-size: 16px; width: 100%; box-sizing: border-box; background: #30bced; color: white; font-weight: bold; cursor: pointer; }
        .search-box { display: flex; gap: 5px; background: #020c1b; padding: 10px; border-bottom: 1px solid #233554; }
        .search-box input { flex: 1; background: #172a45; color: white; border: 1px solid #30bced; }
        .search-box button { width: auto; background: #30bced; }
        .messages { flex: 1; padding: 15px; overflow-y: auto; display: flex; flex-direction: column; gap: 10px; background: #0a192f; }
        .msg { padding: 12px; border-radius: 12px; max-width: 75%; word-wrap: break-word; box-shadow: 0 2px 5px rgba(0,0,0,0.2); color: black; font-weight: 500; }
        .binafsi { background: #ffd166; align-self: flex-end; border-bottom-right-radius: 2px; }
        .wengine { background: #ef476f; align-self: flex-start; border-bottom-left-radius: 2px; color: white; }
        .wengine b { color: #020c1b; }
        .media-preview { max-width: 100%; border-radius: 8px; margin-top: 5px; box-shadow: 0 1px 3px rgba(0,0,0,0.3); }
        .footer-input { padding: 10px; background: #020c1b; display: flex; gap: 8px; align-items: center; }
        .footer-input input { background: #172a45; color: white; border: 1px solid #233554; }
        .file-btn { background: #ef476f; width: auto; padding: 10px 15px; color: white; }
        .send-btn { width: auto; background: #ffd166; color: #020c1b; }
    </style>
</head>
<body>
    <div class="app-container">
        <div class="header">
            <span>🔵 ABESAMchat</span>
            <span id="jina_langu" style="font-size: 14px; background: #172a45; color: #ffd166; padding: 5px 10px; border-radius: 15px;">Mgeni</span>
        </div>
        <div id="skrini_sajili" class="screen">
            <h3 style="text-align:center; color:#ffd166; margin-top: 50px;">Karibu ABESAMchat</h3>
            <p style="color: #8892b0; text-align: center; font-size: 14px;">Sajili akaunti yako kuanza kuchat</p>
            <input type="text" id="reg_jina" placeholder="Jina Lako Kamili" required>
            <input type="text" id="reg_user" placeholder="Chagua Username (Mfano: abesam1)" required>
            <button style="background: #ef476f;" onclick="sajiliMtumiaji()">Anza Sasa</button>
        </div>
        <div id="skrini_chat" class="screen" style="display:none; padding:0;">
            <div class="search-box">
                <input type="text" id="search_user" placeholder="Tafuta mtu kwa username...">
                <button onclick="tafutaMtu()">Tafuta</button>
            </div>
            <div id="search_status" style="text-align:center; color:#ffd166; font-size:13px; padding: 5px; background: #020c1b;">Unachat na: Wote Duniani</div>
            <div class="messages" id="kioo_cha_soga"></div>
            <div class="footer-input">
                <input type="file" id="faili_input" accept="image/*,video/*" style="display:none;" onchange="tumaFaili(this)">
                <button class="file-btn" onclick="document.getElementById('faili_input').click()">📁</button>
                <input type="text" id="ujumbe_input" placeholder="Andika ujumbe...">
                <button class="send-btn" onclick="tumaMesejiYaMaandishi()">Tuma</button>
            </div>
        </div>
    </div>
    <script>
        var socket = io();
        var myUsername = "";
        var chatPartner = "Wote"; 

        function sajiliMtumiaji() {
            var jina = document.getElementById('reg_jina').value;
            var user = document.getElementById('reg_user').value.trim().toLowerCase();
            if(jina !== "" && user !== "") {
                myUsername = user;
                document.getElementById('jina_langu').innerText = "@" + user;
                fetch('/api/sajili', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({username: user, jina: jina})
                }).then(() => {
                    document.getElementById('skrini_sajili').style.display = 'none';
                    document.getElementById('skrini_chat').style.display = 'flex';
                });
            }
        }
        function tafutaMtu() {
            var target = document.getElementById('search_user').value.trim().toLowerCase();
            if(target !== "") {
                fetch('/api/tafuta?user=' + target)
                .then(res => res.json())
                .then(data => {
                    if(data.exists) {
                        chatPartner = target;
                        document.getElementById('search_status').innerText = "Unachat na: " + data.jina + " (@" + target + ")";
                    } else {
                        document.getElementById('search_status').innerText = "❌ Hamna mtu mwenye username hiyo!";
                    }
                });
            }
        }
        function tumaMesejiYaMaandishi() {
            var input = document.getElementById('ujumbe_input');
            if(input.value.trim() !== "") {
                socket.emit('tuma_data', {
                    kutoka: myUsername,
                    aina: 'text',
                    maandishi: input.value,
                    kwenda: chatPartner
                });
                input.value = "";
            }
        }
        function tumaFaili(element) {
            var file = element.files[0];
            var reader = new FileReader();
            reader.onloadend = function() {
                socket.emit('tuma_data', {
                    kutoka: myUsername,
                    aina: file.type.startsWith('image/') ? 'image' : 'video',
                    maandishi: reader.result, 
                    kwenda: chatPartner
                });
            }
            if (file) { reader.readAsDataURL(file); }
        }
        socket.on('pokea_data', function(data) {
            var kioo = document.getElementById('kioo_cha_soga');
            var kitalu = document.createElement('div');
            kitalu.className = 'msg ' + (data.kutoka === myUsername ? 'binafsi' : 'wengine');
            var neno_la_mtu = "<b>@" + data.kutoka + ":</b><br>";
            if(data.aina === 'text') {
                kitalu.innerHTML = neno_la_mtu + data.maandishi;
            } else if(data.aina === 'image') {
                kitalu.innerHTML = neno_la_mtu + "<img src='" + data.maandishi + "' class='media-preview'>";
            } else if(data.aina === 'video') {
                kitalu.innerHTML = neno_la_mtu + "<video src='" + data.maandishi + "' class='media-preview' controls></video>";
            }
            kioo.appendChild(kitalu);
            kioo.scrollTop = kioo.scrollHeight;
        });
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(UKURASA_ABESAM)

@app.route('/api/sajili', methods=['POST'])
def api_sajili():
    data = request.json
    watumiaji_db[data['username']] = data['jina']
    return jsonify({"status": "success"})

@app.route('/api/tafuta', methods=['GET'])
def api_tafuta():
    user = request.args.get('user')
    if user in watumiaji_db:
        return jsonify({"exists": True, "jina": watumiaji_db[user]})
    return jsonify({"exists": False})

@socketio.on('tuma_data')
def handle_data(data):
    emit('pokea_data', data, broadcast=True)

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=8080)

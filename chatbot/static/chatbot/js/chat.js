let map;
let markers = [];

document.addEventListener('DOMContentLoaded', () => {
    const chatMessages = document.getElementById('chat-messages');
    chatMessages.scrollTop = chatMessages.scrollHeight;

    // Enter key to send
    document.getElementById('message-input').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') sendMessage();
    });
});

function addMessage(text, type, risk = null) {
    const chatMessages = document.getElementById('chat-messages');
    
    const messageDiv = document.createElement('div');
    messageDiv.classList.add('message', type);
    
    if (risk) {
        messageDiv.classList.add(`risk-${risk}`);
    }

    // Convert markdown-like headers and bold to simple HTML
    let formattedText = text
        .replace(/### (.*)/g, '<h3>$1</h3>')
        .replace(/\*\* (.*) \*\*/g, '<strong>$1</strong>')
        .replace(/\*(.*)\*/g, '<em>$1</em>')
        .replace(/\n/g, '<br>');

    messageDiv.innerHTML = `
        <div class="message-content">${formattedText}</div>
        <span class="message-time">${new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'})}</span>
    `;

    chatMessages.appendChild(messageDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function showTyping() {
    const chatMessages = document.getElementById('chat-messages');
    const typingDiv = document.createElement('div');
    typingDiv.classList.add('message', 'bot', 'typing-indicator');
    typingDiv.id = 'typing-indicator';
    typingDiv.innerHTML = `
        <div class="typing">
            <div class="dot"></div>
            <div class="dot"></div>
            <div class="dot"></div>
        </div>
    `;
    chatMessages.appendChild(typingDiv);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function removeTyping() {
    const indicator = document.getElementById('typing-indicator');
    if (indicator) indicator.remove();
}

function sendMessage() {
    const input = document.getElementById('message-input');
    const message = input.value.trim();
    
    if (!message) return;

    addMessage(message, 'user');
    input.value = '';
    
    showTyping();

    const formData = new FormData();
    formData.append('message', message);

    fetch('/chat/', {
        method: 'POST',
        body: formData
    })
    .then(res => res.json())
    .then(data => {
        removeTyping();
        addMessage(data.response, 'bot');
    })
    .catch(err => {
        removeTyping();
        addMessage("Sorry, I'm having trouble connecting right now.", 'bot');
    });
}

function checkSymptom() {
    const msg = prompt("Please describe your symptoms in detail:");
    if (!msg) return;

    addMessage(msg, 'user');
    showTyping();

    fetch('/symptom/', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ message: msg })
    })
    .then(res => res.json())
    .then(data => {
        removeTyping();
        addMessage(data.response, 'bot', data.risk_level);
    })
    .catch(err => {
        removeTyping();
        addMessage("Error analyzing symptoms.", 'bot');
    });
}

function getHospitals() {
    if (!navigator.geolocation) {
        alert("Geolocation is not supported by your browser");
        return;
    }

    showTyping();
    addMessage("Locating nearby hospitals...", "bot");

    navigator.geolocation.getCurrentPosition(position => {
        const { latitude, longitude } = position.coords;

        fetch(`/real-hospitals/?lat=${latitude}&lng=${longitude}`)
        .then(res => res.json())
        .then(data => {
            removeTyping();
            if (data.hospitals && data.hospitals.length > 0) {
                let html = "<strong>Found these hospitals nearby:</strong><br><br>";
                data.hospitals.forEach((h, index) => {
                    html += `${index + 1}. <strong>${h.name}</strong><br>`;
                    html += `📍 ${h.distance} km away (~${h.duration} mins)<br>`;
                    html += `📞 ${h.phone}<br>`;
                    html += `<a href="https://www.google.com/maps/dir/?api=1&destination=${h.lat},${h.lon}" target="_blank" style="color:var(--accent)">Get Directions</a><br><br>`;
                });
                addMessage(html, "bot");
                showMap(latitude, longitude, data.hospitals);
            } else {
                addMessage("No hospitals found within 5km.", "bot");
            }
        })
        .catch(err => {
            removeTyping();
            addMessage("Failed to fetch hospital data.", "bot");
        });
    }, () => {
        removeTyping();
        addMessage("Please enable location access to find nearby hospitals.", "bot");
    });
}

function showMap(userLat, userLng, hospitals) {
    const modal = document.getElementById('map-modal');
    modal.style.display = 'block';

    if (!map) {
        map = L.map('map').setView([userLat, userLng], 13);
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '© OpenStreetMap contributors'
        }).addTo(map);
    } else {
        map.setView([userLat, userLng], 13);
        markers.forEach(m => map.removeLayer(m));
        markers = [];
    }

    // User marker
    const userMarker = L.marker([userLat, userLng]).addTo(map)
        .bindPopup('You are here').openPopup();
    markers.push(userMarker);

    // Hospital markers
    hospitals.forEach(h => {
        const marker = L.marker([h.lat, h.lon]).addTo(map)
            .bindPopup(`<b>${h.name}</b><br>${h.distance} km away`);
        markers.push(marker);
    });
}

function closeModal() {
    document.getElementById('map-modal').style.display = 'none';
}

function updateProfile() {
    const name = prompt("Enter your name:");
    const age = prompt("Enter your age:");
    const city = prompt("Enter your city:");
    
    if (!name) return;

    const formData = new FormData();
    formData.append('name', name);
    formData.append('age', age);
    formData.append('city', city);

    fetch('/save/', {
        method: 'POST',
        body: formData
    })
    .then(res => res.json())
    .then(data => {
        document.getElementById('p-name').innerText = data.patient.name;
        document.getElementById('p-age').innerText = data.patient.age;
        document.getElementById('p-city').innerText = data.patient.city;
        alert(data.message);
    });
}

function clearChat() {
    if (confirm("Clear chat history?")) {
        fetch('/clear-chat/')
        .then(() => location.reload());
    }
}

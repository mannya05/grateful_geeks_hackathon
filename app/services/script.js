let step = 0;  // 0 = language, 1 = patient, 2 = chat
let lang = "en";
let lastMsgType = null;

const log = document.getElementById('log');
const input = document.getElementById('user-input');
const sendBtn = document.getElementById('send');

// Function to add a message to the chat log
function addMsg(who, text, kind = 'bot') {
  const div = document.createElement('div');
  div.className = 'msg ' + kind;

  const whoEl = document.createElement('span');
  whoEl.className = 'who';
  whoEl.textContent = who + ": ";
  div.appendChild(whoEl);

  div.appendChild(document.createTextNode(text));
  log.appendChild(div);
  log.scrollTop = log.scrollHeight;
}

// Main chat logic
async function handleChat(userText) {
  const textLower = userText.toLowerCase().trim();

  // Step 0 → Set language
  if (step === 0) {
    lang = textLower;
    addMsg("CareSync", `Language set to: ${lang}\nNow enter your patient ID or full name.`, "bot");
    step = 1;
    return;
  }

  // Prepare request payload
  const payload = {
    message: userText,
    lang: lang,
    last_msg_type: lastMsgType,
    patient_id: step === 1 ? userText : null
  };

  // Log raw request in chat
  // addMsg("Debug", `Raw Request: ${JSON.stringify(payload)}`, "debug");

  try {
    const response = await fetch("http://127.0.0.1:8000/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });

    const data = await response.json();

    // Log full backend response in chat
    // addMsg("Debug", `Raw Response: ${JSON.stringify(data)}`, "debug");

    // Show bot reply
    addMsg("CareSync", data.reply, "bot");

    // Update state
    lastMsgType = data.last_msg_type;
    if (step === 1) step = 2;

  } catch (err) {
    console.error("⚠️ Backend error:", err);
    addMsg("CareSync", "⚠️ Unable to reach server. Is backend running?", "bot");
  }
}

// Send button
sendBtn.addEventListener('click', async () => {
  const text = input.value.trim();
  if (!text) return;

  addMsg('You', text, 'user');
  input.value = '';
  await handleChat(text);
});

// Enter key
input.addEventListener('keydown', (e) => {
  if (e.key === 'Enter') sendBtn.click();
});

// Initial greeting
addMsg('CareSync', '🤖 Welcome to the Patient Chatbot!\nPlease enter your preferred language code (e.g., en, he, ar, hi).', 'bot');

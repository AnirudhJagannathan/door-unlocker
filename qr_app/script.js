// Load or create a unique secret for this device
let secret = localStorage.getItem("device_secret");
if (!secret) {
  secret = crypto.randomUUID();  // unique per device
  localStorage.setItem("device_secret", secret);
}

// Generate a token = secret + timestamp
function generateToken() {
  const now = Date.now();
  return secret + ":" + now;
}

// Render QR code + show raw token for debugging
function renderQR() {
  const token = generateToken();
  document.getElementById("token").textContent = token;
  QRCode.toCanvas(document.getElementById("qrcode"), token, { width: 250 });
}

// Refresh QR every 30s
renderQR();
setInterval(renderQR, 30000);


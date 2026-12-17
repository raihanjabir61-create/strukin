/**
 * Server WebSocket terpisah menggunakan Node.js + Socket.IO (Materi 9).
 * Menampilkan online client count, timestamp, riwayat event, dan server push tiap 5 detik.
 */

const http = require("http");
const path = require("path");
const { Server } = require("socket.io");
require("dotenv").config({ path: path.resolve(__dirname, "../../.env") });

const PORT = Number(process.env.WS_PORT || 4000);
const CORS_ORIGIN = process.env.WS_CORS_ORIGIN || "http://localhost:3000";

const httpServer = http.createServer((req, res) => {
  if (req.url === "/health") {
    res.writeHead(200, { "Content-Type": "application/json" });
    res.end(JSON.stringify({ status: "ok", service: "strukin-websocket" }));
    return;
  }
  res.writeHead(404);
  res.end();
});

const io = new Server(httpServer, {
  cors: {
    origin: CORS_ORIGIN.split(",").map((s) => s.trim()),
    methods: ["GET", "POST"],
  },
});

let onlineCount = 0;

function nowIso() {
  return new Date().toISOString();
}

io.on("connection", (socket) => {
  onlineCount += 1;
  const connectedPayload = {
    event: "client_connected",
    client_id: socket.id,
    online_count: onlineCount,
    timestamp: nowIso(),
    message: `Klien ${socket.id.slice(0, 6)} terhubung ke monitoring StrukIn`,
  };

  io.emit("online_count", { online_count: onlineCount, timestamp: nowIso() });
  io.emit("client_connected", connectedPayload);

  socket.on("receipt_processing_update", (data) => {
    io.emit("receipt_processing_update", {
      event: "receipt_processing_update",
      ...data,
      timestamp: nowIso(),
    });
  });

  socket.on("disconnect", () => {
    onlineCount = Math.max(0, onlineCount - 1);
    const disconnectedPayload = {
      event: "client_disconnected",
      client_id: socket.id,
      online_count: onlineCount,
      timestamp: nowIso(),
      message: `Klien ${socket.id.slice(0, 6)} terputus dari monitoring StrukIn`,
    };
    io.emit("online_count", { online_count: onlineCount, timestamp: nowIso() });
    io.emit("client_disconnected", disconnectedPayload);
  });
});

// Server push berkala setiap 5 detik sesuai ketentuan Materi 9
const pushInterval = setInterval(() => {
  io.emit("server_update", {
    event: "server_update",
    timestamp: nowIso(),
    online_count: onlineCount,
    message: "Monitoring StrukIn diperbarui otomatis (interval 5 detik)",
  });
}, 5000);

function shutdown() {
  clearInterval(pushInterval);
  io.close(() => {
    httpServer.close(() => {
      process.exit(0);
    });
  });
}

process.on("SIGINT", shutdown);
process.on("SIGTERM", shutdown);

httpServer.listen(PORT, () => {
  console.log(`[StrukIn WebSocket] Socket.IO server berjalan di http://localhost:${PORT}`);
});

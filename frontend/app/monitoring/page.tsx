"use client";

import { useEffect, useState } from "react";
import { io, Socket } from "socket.io-client";

interface MonitoringMessage {
  event: string;
  timestamp: string;
  online_count?: number;
  message?: string;
  client_id?: string;
}

const WS_URL = process.env.NEXT_PUBLIC_WS_URL || "http://localhost:4000";

export default function MonitoringPage() {
  const [connected, setConnected] = useState(false);
  const [onlineCount, setOnlineCount] = useState<number>(0);
  const [lastTimestamp, setLastTimestamp] = useState<string>("-");
  const [history, setHistory] = useState<MonitoringMessage[]>([]);

  useEffect(() => {
    const socket: Socket = io(WS_URL, { transports: ["websocket", "polling"] });

    function pushMessage(msg: MonitoringMessage) {
      setLastTimestamp(msg.timestamp);
      setHistory((prev) => [msg, ...prev].slice(0, 30));
    }

    socket.on("connect", () => setConnected(true));
    socket.on("disconnect", () => setConnected(false));

    socket.on("online_count", (data: { online_count: number; timestamp: string }) => {
      setOnlineCount(data.online_count);
      setLastTimestamp(data.timestamp);
    });

    socket.on("client_connected", (data: MonitoringMessage) => pushMessage(data));
    socket.on("client_disconnected", (data: MonitoringMessage) => pushMessage(data));
    socket.on("server_update", (data: MonitoringMessage) => {
      if (typeof data.online_count === "number") setOnlineCount(data.online_count);
      pushMessage(data);
    });
    socket.on("receipt_processing_update", (data: MonitoringMessage) => pushMessage(data));

    return () => {
      socket.disconnect();
    };
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Real-Time Monitoring (Socket.IO)</h1>
        <p className="text-sm text-slate-500">
          Terhubung ke server WebSocket Node.js ({WS_URL}) dengan pembaruan otomatis tiap 5 detik.
        </p>
      </div>

      <div className="grid gap-4 sm:grid-cols-3">
        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <p className="text-xs uppercase text-slate-500">Status Koneksi</p>
          <p
            className={`mt-2 text-lg font-bold ${
              connected ? "text-emerald-600" : "text-red-600"
            }`}
          >
            {connected ? "Terhubung (Online)" : "Terputus (Offline)"}
          </p>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <p className="text-xs uppercase text-slate-500">Klien Online</p>
          <p className="mt-2 text-2xl font-bold text-slate-900">{onlineCount}</p>
        </div>

        <div className="rounded-xl border border-slate-200 bg-white p-5">
          <p className="text-xs uppercase text-slate-500">Timestamp Terakhir</p>
          <p className="mt-2 text-sm font-mono text-slate-700">{lastTimestamp}</p>
        </div>
      </div>

      <div className="rounded-xl border border-slate-200 bg-white p-5">
        <h2 className="text-base font-semibold text-slate-900">Riwayat Pesan WebSocket</h2>
        {history.length === 0 ? (
          <p className="mt-3 text-sm text-slate-500">Menunggu event dari server...</p>
        ) : (
          <ul className="mt-3 space-y-2 text-xs font-mono">
            {history.map((item, idx) => (
              <li key={idx} className="rounded-md bg-slate-50 p-2.5 text-slate-700">
                <span className="font-bold text-emerald-700">[{item.event}]</span>{" "}
                <span className="text-slate-500">{item.timestamp}</span> —{" "}
                {item.message || JSON.stringify(item)}
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}

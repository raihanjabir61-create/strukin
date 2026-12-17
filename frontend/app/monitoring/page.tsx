"use client";

import { useEffect, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { io, Socket } from "socket.io-client";
import { Radio, Users } from "lucide-react";
import {
  BentoSurface,
  LivePulseDot,
  SPRING_PHYSICS,
} from "@/components/MotionPrimitives";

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
      <div className="space-y-1">
        <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-[#0d7c66]">
          <LivePulseDot active={connected} />
          <span>Node.js + Socket.IO</span>
        </div>
        <h1 className="text-2xl font-bold tracking-tight text-[#133446] sm:text-3xl">
          Real-Time Monitoring
        </h1>
        <p className="text-sm text-zinc-500">
          Terhubung ke server WebSocket <span className="font-mono-num">{WS_URL}</span> dengan
          pembaruan otomatis setiap 5 detik.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <BentoSurface className="flex items-center justify-between lg:col-span-5" delay={0.04}>
          <div>
            <p className="text-xs font-semibold uppercase tracking-wider text-zinc-500">
              Status Koneksi
            </p>
            <p
              className={`mt-2 text-xl font-bold ${
                connected ? "text-emerald-700" : "text-red-600"
              }`}
            >
              {connected ? "Terhubung (Online)" : "Terputus (Offline)"}
            </p>
            <p className="font-mono-num mt-1 text-xs text-zinc-400">
              Update: {lastTimestamp}
            </p>
          </div>
          <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-emerald-50 text-emerald-700">
            <Radio className="h-5 w-5" strokeWidth={1.75} />
          </div>
        </BentoSurface>

        <BentoSurface className="flex items-center justify-between lg:col-span-7" delay={0.08}>
          <div>
            <p className="text-xs font-semibold uppercase tracking-wider text-zinc-500">
              Klien Aktif Saat Ini
            </p>
            <p className="font-mono-num mt-1 text-4xl font-bold text-zinc-900">{onlineCount}</p>
          </div>
          <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-slate-100 text-zinc-700">
            <Users className="h-5 w-5" strokeWidth={1.75} />
          </div>
        </BentoSurface>
      </div>

      <BentoSurface delay={0.12}>
        <h2 className="text-base font-semibold text-zinc-900">Riwayat Event WebSocket</h2>
        {history.length === 0 ? (
          <p className="mt-4 text-sm text-zinc-500">Menunggu event dari server...</p>
        ) : (
          <ul className="mt-4 space-y-2 text-xs">
            <AnimatePresence initial={false}>
              {history.map((item, idx) => (
                <motion.li
                  key={`${item.timestamp}-${item.event}-${idx}`}
                  initial={{ opacity: 0, y: -8 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={SPRING_PHYSICS}
                  className="font-mono-num rounded-2xl border border-slate-200/70 bg-slate-50 px-4 py-2.5 text-zinc-700"
                >
                  <span className="font-bold text-emerald-700">[{item.event}]</span>{" "}
                  <span className="text-zinc-400">{item.timestamp}</span> —{" "}
                  {item.message || JSON.stringify(item)}
                </motion.li>
              ))}
            </AnimatePresence>
          </ul>
        )}
      </BentoSurface>
    </div>
  );
}

import { useState, useEffect } from "react";

interface LogEntry {
  time: string;
  message: string;
  type: "broadcast" | "route" | "disconnect" | "reroute" | "delivered";
}

const initialLogs: LogEntry[] = [
  { time: "12:41:02", message: "Node A broadcast emergency message", type: "broadcast" },
  { time: "12:41:05", message: "Route established A → B → C → D", type: "route" },
  { time: "12:41:12", message: "Node C relayed message to F", type: "route" },
  { time: "12:41:18", message: "Message delivered to Node F", type: "delivered" },
  { time: "12:42:01", message: "Node G disconnected — signal lost", type: "disconnect" },
  { time: "12:42:03", message: "Network rerouted via D → E", type: "reroute" },
  { time: "12:42:15", message: "Node H joined mesh network", type: "broadcast" },
  { time: "12:42:30", message: "Route established H → D → E", type: "route" },
  { time: "12:43:01", message: "Message delivered via B → D", type: "delivered" },
];

const newMessages: LogEntry[] = [
  { time: "", message: "Node A broadcast location ping", type: "broadcast" },
  { time: "", message: "Route optimized A → B → D (2 hops)", type: "route" },
  { time: "", message: "Node E signal unstable — switching relay", type: "reroute" },
  { time: "", message: "Emergency beacon from Sector 4", type: "broadcast" },
  { time: "", message: "Message delivered to all sector nodes", type: "delivered" },
  { time: "", message: "Node F relayed 12 messages", type: "route" },
];

const typeStyles: Record<string, string> = {
  broadcast: "border-l-mesh-blue text-mesh-blue",
  route: "border-l-mesh-green text-mesh-green",
  disconnect: "border-l-mesh-red text-mesh-red",
  reroute: "border-l-mesh-amber text-mesh-amber",
  delivered: "border-l-mesh-cyan text-mesh-cyan",
};

const typeIcon: Record<string, string> = {
  broadcast: "📡",
  route: "🔗",
  disconnect: "⚠️",
  reroute: "🔄",
  delivered: "✅",
};

function getTime() {
  const now = new Date();
  return `${String(now.getHours()).padStart(2, "0")}:${String(now.getMinutes()).padStart(2, "0")}:${String(now.getSeconds()).padStart(2, "0")}`;
}

export function MessageLog() {
  const [logs, setLogs] = useState<LogEntry[]>(initialLogs);

  useEffect(() => {
    let idx = 0;
    const interval = setInterval(() => {
      const entry = newMessages[idx % newMessages.length];
      setLogs((prev) => [{ ...entry, time: getTime() }, ...prev].slice(0, 20));
      idx++;
    }, 4000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="mesh-card-glow flex flex-col gap-3 h-full">
      <div className="flex items-center justify-between">
        <h2 className="text-sm font-semibold text-foreground">Message Routing Log</h2>
        <span className="relative flex h-2 w-2">
          <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-green-400 opacity-75" />
          <span className="relative inline-flex h-2 w-2 rounded-full bg-green-500" />
        </span>
      </div>
      <div className="flex flex-col gap-1 overflow-y-auto scrollbar-thin max-h-[240px]">
        {logs.map((log, i) => (
          <div
            key={`${log.time}-${i}`}
            className={`flex items-start gap-2 border-l-2 py-1.5 pl-3 transition-all ${typeStyles[log.type]}`}
            style={{
              animation: i === 0 ? "slide-in-up 0.3s ease-out" : "none",
              opacity: Math.max(0.4, 1 - i * 0.06),
            }}
          >
            <span className="text-[10px] shrink-0">{typeIcon[log.type]}</span>
            <div className="flex flex-col">
              <span className="text-[10px] font-mono text-muted-foreground">{log.time}</span>
              <span className="text-xs text-foreground/80">{log.message}</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

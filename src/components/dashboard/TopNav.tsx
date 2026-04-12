import { useState, useEffect } from "react";

export function TopNav() {
  const [nodeCount, setNodeCount] = useState(0);
  const [latency, setLatency] = useState(0);

  useEffect(() => {
    const interval = setInterval(() => {
      setNodeCount(Math.floor(Math.random() * 3) + 23);
      setLatency(Math.floor(Math.random() * 15) + 12);
    }, 3000);
    setNodeCount(24);
    setLatency(18);
    return () => clearInterval(interval);
  }, []);

  return (
    <nav className="mesh-card flex items-center justify-between px-6 py-3">
      <div className="flex items-center gap-4">
        {/* Logo mark */}
        <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-primary/10 glow-blue">
          <svg className="h-5 w-5 text-mesh-blue" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={2}>
            <path strokeLinecap="round" d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5" />
          </svg>
        </div>
        <div>
          <h1 className="text-lg font-bold tracking-tight text-foreground">
            MeshLink <span className="text-mesh-blue">Command Dashboard</span>
          </h1>
          <p className="text-xs text-muted-foreground font-mono">
            Infrastructure-Independent Communication Network
          </p>
        </div>
      </div>

      <div className="flex items-center gap-6">
        {/* Mesh Status */}
        <div className="flex items-center gap-2">
          <span className="relative flex h-2 w-2">
            <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-green-400 opacity-75"></span>
            <span className="relative inline-flex h-2 w-2 rounded-full bg-green-500"></span>
          </span>
          <span className="inline-flex items-center rounded-full bg-green-500/10 px-2.5 py-0.5 text-xs font-medium text-green-400">
            MESH ACTIVE
          </span>
        </div>

        {/* Connected Nodes */}
        <div className="flex items-center gap-2 rounded-md border border-border/20 bg-secondary/50 px-3 py-1.5">
          <svg className="h-4 w-4 text-mesh-blue" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={2}>
            <circle cx="12" cy="12" r="3" />
            <path d="M12 1v4M12 19v4M4.22 4.22l2.83 2.83M16.95 16.95l2.83 2.83M1 12h4M19 12h4M4.22 19.78l2.83-2.83M16.95 7.05l2.83-2.83" />
          </svg>
          <span className="text-xs text-muted-foreground">Nodes:</span>
          <span className="text-xs font-bold font-mono text-mesh-blue">{nodeCount}</span>
        </div>

        {/* Latency */}
        <div className="flex items-center gap-2 rounded-md border border-border/20 bg-secondary/50 px-3 py-1.5">
          <svg className="h-4 w-4 text-mesh-cyan" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={2}>
            <path strokeLinecap="round" d="M13 10V3L4 14h7v7l9-11h-7z" />
          </svg>
          <span className="text-xs text-muted-foreground">Latency:</span>
          <span className="text-xs font-bold font-mono text-mesh-cyan">{latency}ms</span>
        </div>

        {/* Notification */}
        <div className="relative inline-flex">
          <button className="rounded-md border border-border/20 p-2 text-foreground/70 transition-colors hover:bg-muted">
            <svg className="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9" />
            </svg>
          </button>
          <span className="absolute -right-1 -top-1 flex h-4 w-4 items-center justify-center rounded-full bg-mesh-red text-[10px] font-medium text-foreground">
            3
          </span>
        </div>
      </div>
    </nav>
  );
}

const nodes = [
  { id: "A", status: "online", battery: 87, signal: 92, lastSeen: "Just now" },
  { id: "B", status: "online", battery: 64, signal: 88, lastSeen: "2s ago" },
  { id: "C", status: "online", battery: 45, signal: 76, lastSeen: "5s ago" },
  { id: "D", status: "online", battery: 91, signal: 95, lastSeen: "1s ago" },
  { id: "E", status: "unstable", battery: 23, signal: 34, lastSeen: "12s ago" },
  { id: "F", status: "online", battery: 78, signal: 81, lastSeen: "3s ago" },
  { id: "G", status: "offline", battery: 0, signal: 0, lastSeen: "4m ago" },
  { id: "H", status: "online", battery: 56, signal: 70, lastSeen: "2s ago" },
];

const statusStyles: Record<string, { dot: string; badge: string; label: string }> = {
  online: {
    dot: "bg-green-500",
    badge: "bg-green-500/10 text-green-400",
    label: "Online",
  },
  offline: {
    dot: "bg-red-500",
    badge: "bg-red-500/10 text-red-400",
    label: "Offline",
  },
  unstable: {
    dot: "bg-yellow-500",
    badge: "bg-yellow-500/10 text-yellow-400",
    label: "Unstable",
  },
};

export function NodeStatusPanel() {
  return (
    <div className="mesh-card-glow flex flex-col gap-3 h-full">
      <h2 className="text-sm font-semibold text-foreground">Node Status</h2>
      <div className="flex flex-col gap-2 overflow-y-auto scrollbar-thin max-h-[420px]">
        {nodes.map((node, i) => {
          const s = statusStyles[node.status];
          return (
            <div
              key={node.id}
              className="flex items-center gap-3 rounded-md border border-border/20 bg-secondary/30 px-3 py-2.5 transition-colors hover:bg-secondary/60"
              style={{
                animation: `slide-in-up 0.3s ease-out ${i * 60}ms both`,
              }}
            >
              {/* Node ID */}
              <div className="flex h-8 w-8 items-center justify-center rounded-md border border-border/20 bg-background font-mono text-xs font-bold text-foreground">
                {node.id}
              </div>

              <div className="flex flex-1 flex-col gap-1">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-medium text-foreground">Node {node.id}</span>
                  <span className={`inline-flex items-center gap-1.5 rounded-full px-2 py-0.5 text-[10px] font-medium ${s.badge}`}>
                    <span className={`h-1.5 w-1.5 rounded-full ${s.dot}`} />
                    {s.label}
                  </span>
                </div>
                <div className="flex items-center gap-3 text-[10px] text-muted-foreground">
                  <span className="flex items-center gap-1">
                    <svg className="h-3 w-3" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={2}>
                      <rect x="6" y="7" width="12" height="14" rx="1" />
                      <rect x="9" y="4" width="6" height="3" rx="0.5" />
                    </svg>
                    {node.battery}%
                  </span>
                  <span className="flex items-center gap-1">
                    <svg className="h-3 w-3" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={2}>
                      <path d="M1 1h4l2.68 13.39a2 2 0 0 0 2 1.61h9.72a2 2 0 0 0 2-1.61L23 6H6" />
                    </svg>
                    {node.signal}%
                  </span>
                  <span>{node.lastSeen}</span>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

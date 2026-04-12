import { useState, useEffect, useCallback } from "react";

interface MeshNode {
  id: string;
  x: number;
  y: number;
  status: "online" | "offline" | "unstable";
}

interface MeshEdge {
  from: string;
  to: string;
}

const NODES: MeshNode[] = [
  { id: "A", x: 120, y: 100, status: "online" },
  { id: "B", x: 300, y: 80, status: "online" },
  { id: "C", x: 480, y: 120, status: "online" },
  { id: "D", x: 300, y: 250, status: "online" },
  { id: "E", x: 480, y: 270, status: "unstable" },
  { id: "F", x: 660, y: 100, status: "online" },
  { id: "G", x: 660, y: 260, status: "offline" },
  { id: "H", x: 140, y: 260, status: "online" },
];

const EDGES: MeshEdge[] = [
  { from: "A", to: "B" },
  { from: "B", to: "C" },
  { from: "B", to: "D" },
  { from: "D", to: "E" },
  { from: "C", to: "F" },
  { from: "E", to: "G" },
  { from: "A", to: "H" },
  { from: "H", to: "D" },
  { from: "C", to: "E" },
  { from: "F", to: "G" },
];

const ROUTES = [
  ["A", "B", "C", "F"],
  ["H", "D", "E"],
  ["A", "B", "D", "E"],
  ["H", "A", "B", "C"],
  ["F", "C", "B", "A"],
  ["A", "H", "D", "E"],
];

const ROUTE_COLORS = [
  "#22d3ee", // cyan
  "#22c55e", // green
  "#3b82f6", // blue
  "#f59e0b", // amber
  "#a78bfa", // purple
  "#f472b6", // pink
];

const statusColor: Record<string, string> = {
  online: "#22c55e",
  offline: "#ef4444",
  unstable: "#f59e0b",
};

const statusGlow: Record<string, string> = {
  online: "0 0 12px rgba(34,197,94,0.5)",
  offline: "0 0 12px rgba(239,68,68,0.4)",
  unstable: "0 0 12px rgba(245,158,11,0.5)",
};

interface Packet {
  id: number;
  route: string[];
  step: number;
  progress: number;
  colorIndex: number;
  trail: { x: number; y: number; age: number }[];
}

export function MeshVisualization() {
  const [packets, setPackets] = useState<Packet[]>([]);
  const [packetId, setPacketId] = useState(0);
  const [activeRoute, setActiveRoute] = useState<string[] | null>(null);

  const nodeMap = new Map(NODES.map((n) => [n.id, n]));

  const spawnPacket = useCallback(() => {
    const idx = Math.floor(Math.random() * ROUTES.length);
    const route = ROUTES[idx];
    setPacketId((prev) => {
      const newId = prev + 1;
      setPackets((p) => [
        ...p,
        { id: newId, route, step: 0, progress: 0, colorIndex: idx % ROUTE_COLORS.length, trail: [] },
      ]);
      setActiveRoute(route);
      return newId;
    });
  }, []);

  useEffect(() => {
    const interval = setInterval(spawnPacket, 3000);
    spawnPacket();
    return () => clearInterval(interval);
  }, [spawnPacket]);

  useEffect(() => {
    const frame = setInterval(() => {
      setPackets((prev) =>
        prev
          .map((p) => {
            const newProgress = p.progress + 0.025;
            const fromNode = nodeMap.get(p.route[p.step]);
            const toNode = nodeMap.get(p.route[p.step + 1]);
            const currentPos =
              fromNode && toNode
                ? {
                    x: fromNode.x + (toNode.x - fromNode.x) * p.progress,
                    y: fromNode.y + (toNode.y - fromNode.y) * p.progress,
                  }
                : null;

            const newTrail = currentPos
              ? [...p.trail, { ...currentPos, age: 0 }]
                  .map((t) => ({ ...t, age: t.age + 1 }))
                  .filter((t) => t.age < 20)
              : p.trail.map((t) => ({ ...t, age: t.age + 1 })).filter((t) => t.age < 20);

            if (newProgress >= 1) {
              if (p.step + 1 >= p.route.length - 1) return null;
              return { ...p, step: p.step + 1, progress: 0, trail: newTrail };
            }
            return { ...p, progress: newProgress, trail: newTrail };
          })
          .filter(Boolean) as Packet[]
      );
    }, 30);
    return () => clearInterval(frame);
  }, []);

  // Clear active route label after a delay
  useEffect(() => {
    if (!activeRoute) return;
    const t = setTimeout(() => setActiveRoute(null), 2800);
    return () => clearTimeout(t);
  }, [activeRoute]);

  const getPacketPos = (packet: Packet) => {
    const fromNode = nodeMap.get(packet.route[packet.step]);
    const toNode = nodeMap.get(packet.route[packet.step + 1]);
    if (!fromNode || !toNode) return null;
    return {
      x: fromNode.x + (toNode.x - fromNode.x) * packet.progress,
      y: fromNode.y + (toNode.y - fromNode.y) * packet.progress,
    };
  };

  // Check if an edge is part of a currently active packet route
  const isEdgeActive = (from: string, to: string) => {
    return packets.some((p) => {
      for (let i = 0; i < p.route.length - 1; i++) {
        if (
          (p.route[i] === from && p.route[i + 1] === to) ||
          (p.route[i] === to && p.route[i + 1] === from)
        ) {
          return true;
        }
      }
      return false;
    });
  };

  return (
    <div className="mesh-card-glow relative overflow-hidden" style={{ minHeight: 380 }}>
      <div className="mb-3 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <h2 className="text-sm font-semibold text-foreground">Mesh Network Topology</h2>
          <span className="inline-flex items-center rounded-full bg-primary/10 px-2.5 py-0.5 text-xs font-medium text-mesh-blue">
            Live
          </span>
        </div>
        <div className="flex items-center gap-4 text-xs text-muted-foreground">
          <span className="flex items-center gap-1.5">
            <span className="h-2 w-2 rounded-full bg-mesh-green" /> Online
          </span>
          <span className="flex items-center gap-1.5">
            <span className="h-2 w-2 rounded-full bg-mesh-amber" /> Unstable
          </span>
          <span className="flex items-center gap-1.5">
            <span className="h-2 w-2 rounded-full bg-mesh-red" /> Offline
          </span>
        </div>
      </div>

      {/* Active route indicator */}
      {activeRoute && (
        <div
          className="absolute left-4 bottom-4 z-10 rounded-md border border-border/20 bg-background/80 px-3 py-1.5 backdrop-blur-sm"
          style={{ animation: "fade-in 0.3s ease-out, fade-out 0.3s ease-out 2.5s forwards" }}
        >
          <span className="text-[10px] text-muted-foreground mr-1.5">ROUTING</span>
          <span className="font-mono text-xs font-bold text-mesh-cyan">
            {activeRoute.join(" → ")}
          </span>
        </div>
      )}

      <svg viewBox="0 0 780 360" className="w-full" style={{ filter: "drop-shadow(0 0 2px rgba(59,130,246,0.1))" }}>
        <defs>
          <filter id="glow">
            <feGaussianBlur stdDeviation="3" result="coloredBlur" />
            <feMerge>
              <feMergeNode in="coloredBlur" />
              <feMergeNode in="SourceGraphic" />
            </feMerge>
          </filter>
          <filter id="packetGlow">
            <feGaussianBlur stdDeviation="4" result="coloredBlur" />
            <feMerge>
              <feMergeNode in="coloredBlur" />
              <feMergeNode in="coloredBlur" />
              <feMergeNode in="SourceGraphic" />
            </feMerge>
          </filter>
          <radialGradient id="nodeGlow" cx="50%" cy="50%" r="50%">
            <stop offset="0%" stopColor="rgba(59,130,246,0.15)" />
            <stop offset="100%" stopColor="rgba(59,130,246,0)" />
          </radialGradient>
        </defs>

        {/* Grid pattern */}
        {Array.from({ length: 20 }).map((_, i) => (
          <line key={`vg${i}`} x1={i * 40} y1={0} x2={i * 40} y2={360} stroke="rgba(59,130,246,0.03)" strokeWidth={1} />
        ))}
        {Array.from({ length: 10 }).map((_, i) => (
          <line key={`hg${i}`} x1={0} y1={i * 40} x2={780} y2={i * 40} stroke="rgba(59,130,246,0.03)" strokeWidth={1} />
        ))}

        {/* Edges */}
        {EDGES.map((edge) => {
          const from = nodeMap.get(edge.from)!;
          const to = nodeMap.get(edge.to)!;
          const dimmed = from.status === "offline" || to.status === "offline";
          const active = isEdgeActive(edge.from, edge.to);
          return (
            <g key={`${edge.from}-${edge.to}`}>
              {/* Base line */}
              <line
                x1={from.x} y1={from.y} x2={to.x} y2={to.y}
                stroke={dimmed ? "rgba(239,68,68,0.2)" : active ? "rgba(34,211,238,0.35)" : "rgba(59,130,246,0.2)"}
                strokeWidth={dimmed ? 1 : active ? 2 : 1.5}
                strokeDasharray={dimmed ? "4 4" : "none"}
              />
              {/* Glow line for active edges */}
              {active && !dimmed && (
                <line
                  x1={from.x} y1={from.y} x2={to.x} y2={to.y}
                  stroke="rgba(34,211,238,0.12)"
                  strokeWidth={8}
                  filter="url(#glow)"
                />
              )}
              {/* Subtle glow for online edges */}
              {!dimmed && !active && from.status === "online" && to.status === "online" && (
                <line
                  x1={from.x} y1={from.y} x2={to.x} y2={to.y}
                  stroke="rgba(59,130,246,0.06)"
                  strokeWidth={5}
                  filter="url(#glow)"
                />
              )}
            </g>
          );
        })}

        {/* Nodes */}
        {NODES.map((node) => (
          <g key={node.id}>
            <circle
              cx={node.x} cy={node.y} r={24}
              fill="none" stroke={statusColor[node.status]} strokeWidth={1} opacity={0.2}
              style={{
                animation: node.status === "online" ? "pulse-glow 2.5s ease-in-out infinite" : "none",
                transformOrigin: `${node.x}px ${node.y}px`,
              }}
            />
            <circle cx={node.x} cy={node.y} r={20} fill={`${statusColor[node.status]}10`} />
            <circle
              cx={node.x} cy={node.y} r={14}
              fill="hsl(222,44%,9%)"
              stroke={statusColor[node.status]} strokeWidth={2}
              style={{ filter: `drop-shadow(${statusGlow[node.status]})` }}
            />
            <text
              x={node.x} y={node.y + 1}
              textAnchor="middle" dominantBaseline="central"
              fill={statusColor[node.status]}
              fontSize={11} fontWeight={700} fontFamily="'JetBrains Mono', monospace"
            >
              {node.id}
            </text>
          </g>
        ))}

        {/* Packet trails */}
        {packets.map((packet) =>
          packet.trail.map((t, i) => (
            <circle
              key={`trail-${packet.id}-${i}`}
              cx={t.x} cy={t.y}
              r={Math.max(1, 2.5 - t.age * 0.12)}
              fill={ROUTE_COLORS[packet.colorIndex]}
              opacity={Math.max(0, 0.5 - t.age * 0.025)}
            />
          ))
        )}

        {/* Packet heads */}
        {packets.map((packet) => {
          const pos = getPacketPos(packet);
          if (!pos) return null;
          const color = ROUTE_COLORS[packet.colorIndex];
          return (
            <g key={packet.id}>
              <circle cx={pos.x} cy={pos.y} r={8} fill={`${color}15`} />
              <circle cx={pos.x} cy={pos.y} r={5} fill={`${color}30`} filter="url(#packetGlow)" />
              <circle cx={pos.x} cy={pos.y} r={3} fill={color} style={{ filter: `drop-shadow(0 0 8px ${color})` }} />
            </g>
          );
        })}
      </svg>
    </div>
  );
}
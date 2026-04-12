const zones = [
  {
    sector: "Sector 4",
    type: "Medical Emergency",
    severity: "critical",
    color: "bg-red-500/10 border-red-500/30 text-red-400",
    icon: "🏥",
  },
  {
    sector: "Sector 6",
    type: "Structural Collapse",
    severity: "high",
    color: "bg-amber-500/10 border-amber-500/30 text-amber-400",
    icon: "🏚️",
  },
  {
    sector: "Sector 2",
    type: "Resource Shortage",
    severity: "moderate",
    color: "bg-yellow-500/10 border-yellow-500/30 text-yellow-400",
    icon: "📦",
  },
  {
    sector: "Sector 7",
    type: "Communication Blackout",
    severity: "high",
    color: "bg-blue-500/10 border-blue-500/30 text-blue-400",
    icon: "📡",
  },
];

const severityBadge: Record<string, string> = {
  critical: "bg-red-500/10 text-red-400",
  high: "bg-amber-500/10 text-amber-400",
  moderate: "bg-yellow-500/10 text-yellow-400",
};

export function DisasterPanel() {
  return (
    <div className="mesh-card-glow flex flex-col gap-3">
      <div className="flex items-center justify-between">
        <h2 className="text-sm font-semibold text-foreground">Disaster Intelligence</h2>
        <span className="inline-flex items-center rounded-full bg-red-500/10 px-2.5 py-0.5 text-xs font-medium text-red-400">
          AI Analysis
        </span>
      </div>
      <div className="flex flex-col gap-2">
        {zones.map((zone, i) => (
          <div
            key={zone.sector}
            className={`flex items-center gap-3 rounded-md border px-3 py-2.5 ${zone.color}`}
            style={{ animation: `slide-in-up 0.3s ease-out ${i * 80}ms both` }}
          >
            <span className="text-lg">{zone.icon}</span>
            <div className="flex flex-1 flex-col">
              <span className="text-xs font-semibold">{zone.sector}</span>
              <span className="text-[10px] opacity-80">{zone.type}</span>
            </div>
            <span className={`rounded-full px-2 py-0.5 text-[10px] font-medium uppercase ${severityBadge[zone.severity]}`}>
              {zone.severity}
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}

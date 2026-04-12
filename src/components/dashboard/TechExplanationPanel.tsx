import { useState } from "react";

const sections = [
  {
    id: "overview",
    icon: "🌐",
    title: "System Overview",
    accent: "mesh-blue",
    content: `MeshLink is a decentralized disaster communication system that enables smartphones to form a peer-to-peer mesh network without relying on cellular towers, internet infrastructure, or any centralized server. When traditional communication infrastructure fails during natural disasters, conflicts, or remote deployments, MeshLink ensures that affected individuals can still send and receive critical messages.`,
  },
  {
    id: "mesh",
    icon: "🔗",
    title: "Mesh Network Architecture",
    accent: "mesh-green",
    content: `Each smartphone running MeshLink becomes a node in the mesh network. Nodes discover nearby peers using WiFi Direct (peer-to-peer WiFi without an access point). Once connected, every device can send, receive, and — critically — relay messages for other devices. This creates a self-organizing, infrastructure-independent communication fabric.`,
    diagram: "A ⟶ B ⟶ C ⟶ D ⟶ E",
    diagramLabel: "Multi-hop message relay: Even if A cannot directly reach E, intermediate phones relay the message.",
  },
  {
    id: "routing",
    icon: "🛰️",
    title: "Multi-Hop Routing Protocol",
    accent: "mesh-cyan",
    content: `MeshLink implements a custom flooding-based routing protocol optimized for intermittent connectivity. When a node sends a message, it broadcasts to all direct neighbors. Each neighbor checks if it has already seen the message (via a unique message hash). If not, it stores the message and rebroadcasts to its own neighbors. This controlled flooding ensures messages propagate across the entire reachable network.`,
    details: [
      { label: "Discovery", value: "WiFi Direct Service Discovery (mDNS/DNS-SD)" },
      { label: "Transport", value: "TCP sockets over WiFi Direct group" },
      { label: "Deduplication", value: "SHA-256 message hash + bloom filter" },
      { label: "TTL", value: "Configurable hop limit (default: 10 hops)" },
      { label: "Protocol", value: "Custom lightweight binary protocol over TCP" },
    ],
  },
  {
    id: "resilience",
    icon: "🛡️",
    title: "Network Resilience & Self-Healing",
    accent: "mesh-amber",
    content: `The mesh network is inherently resilient. If a node goes offline (battery dies, moves out of range, or is destroyed), the network automatically reroutes messages through alternative paths. There is no single point of failure. The network continuously adapts its topology as nodes join, leave, or move — making it ideal for chaotic disaster environments.`,
    details: [
      { label: "Failover", value: "Automatic rerouting within ~2 seconds" },
      { label: "Redundancy", value: "Multiple simultaneous relay paths" },
      { label: "Recovery", value: "Store-and-forward for offline nodes" },
      { label: "Adaptation", value: "Dynamic topology updates every 3s" },
    ],
  },
  {
    id: "security",
    icon: "🔐",
    title: "Security & Privacy",
    accent: "mesh-blue",
    content: `All messages in MeshLink are end-to-end encrypted using AES-256-GCM. Key exchange is performed via ECDH (Elliptic Curve Diffie-Hellman) during the initial handshake. Relay nodes cannot read the contents of messages they forward — they only see encrypted payloads and routing metadata. Message integrity is verified using HMAC-SHA256 signatures.`,
    details: [
      { label: "Encryption", value: "AES-256-GCM end-to-end" },
      { label: "Key Exchange", value: "ECDH on Curve25519" },
      { label: "Integrity", value: "HMAC-SHA256 message signatures" },
      { label: "Privacy", value: "Zero-knowledge relay (encrypted payload only)" },
    ],
  },
  {
    id: "stack",
    icon: "⚙️",
    title: "Technology Stack",
    accent: "mesh-cyan",
    content: `MeshLink is built as a native Android application using Kotlin. The networking layer uses Android's WiFi P2P (WiFi Direct) API for device discovery and connection. The application layer handles message serialization, routing logic, encryption, and the user interface. The dashboard (this interface) is a React-based real-time monitoring tool for visualizing mesh network state.`,
    details: [
      { label: "Mobile App", value: "Kotlin / Android (WiFi P2P API)" },
      { label: "Networking", value: "WiFi Direct + TCP Sockets" },
      { label: "Dashboard", value: "React + TypeScript + Tailwind CSS" },
      { label: "Serialization", value: "Protocol Buffers (protobuf)" },
      { label: "Storage", value: "SQLite (local message store)" },
    ],
  },
  {
    id: "usecase",
    icon: "🚨",
    title: "Use Cases & Impact",
    accent: "mesh-red",
    content: `MeshLink is designed for scenarios where communication infrastructure is unavailable or destroyed. Primary use cases include natural disaster response (earthquakes, floods, hurricanes), search and rescue operations, refugee camp coordination, protest communication in censored regions, and remote area connectivity. A single MeshLink network can span kilometers through multi-hop relay chains.`,
    details: [
      { label: "Disaster Relief", value: "Coordinate rescue teams without cell towers" },
      { label: "Search & Rescue", value: "Locate survivors via mesh broadcast" },
      { label: "Emergency Alerts", value: "Propagate warnings across entire network" },
      { label: "Resource Mapping", value: "Share supply/medical need locations" },
    ],
  },
];

const accentColorMap: Record<string, string> = {
  "mesh-blue": "border-l-mesh-blue",
  "mesh-green": "border-l-mesh-green",
  "mesh-cyan": "border-l-mesh-cyan",
  "mesh-amber": "border-l-mesh-amber",
  "mesh-red": "border-l-mesh-red",
};

const dotColorMap: Record<string, string> = {
  "mesh-blue": "bg-mesh-blue",
  "mesh-green": "bg-mesh-green",
  "mesh-cyan": "bg-mesh-cyan",
  "mesh-amber": "bg-mesh-amber",
  "mesh-red": "bg-mesh-red",
};

const textColorMap: Record<string, string> = {
  "mesh-blue": "text-mesh-blue",
  "mesh-green": "text-mesh-green",
  "mesh-cyan": "text-mesh-cyan",
  "mesh-amber": "text-mesh-amber",
  "mesh-red": "text-mesh-red",
};

export function TechExplanationPanel() {
  const [expandedId, setExpandedId] = useState<string | null>("overview");

  return (
    <div className="mesh-card-glow flex flex-col gap-4">
      <div className="flex items-center gap-3">
        <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary/10">
          <svg className="h-4 w-4 text-mesh-blue" fill="none" stroke="currentColor" viewBox="0 0 24 24" strokeWidth={2}>
            <path strokeLinecap="round" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
          </svg>
        </div>
        <div>
          <h2 className="text-sm font-semibold text-foreground">Technical Documentation</h2>
          <p className="text-[10px] font-mono text-muted-foreground">MeshLink System Architecture & Protocol Specification</p>
        </div>
      </div>

      <div className="flex flex-col gap-2">
        {sections.map((section, i) => {
          const isExpanded = expandedId === section.id;
          return (
            <div
              key={section.id}
              className={`rounded-md border transition-all duration-300 ${
                isExpanded
                  ? `border-border/40 bg-secondary/40 ${accentColorMap[section.accent]} border-l-2`
                  : "border-border/20 bg-secondary/20 border-l-2 border-l-transparent"
              }`}
              style={{ animation: `slide-in-up 0.3s ease-out ${i * 50}ms both` }}
            >
              <button
                onClick={() => setExpandedId(isExpanded ? null : section.id)}
                className="flex w-full items-center gap-3 px-4 py-3 text-left"
              >
                <span className="text-base">{section.icon}</span>
                <span className={`flex-1 text-xs font-semibold ${isExpanded ? textColorMap[section.accent] : "text-foreground/80"}`}>
                  {section.title}
                </span>
                <svg
                  className={`h-4 w-4 text-muted-foreground transition-transform duration-200 ${isExpanded ? "rotate-180" : ""}`}
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                  strokeWidth={2}
                >
                  <path strokeLinecap="round" d="M19 9l-7 7-7-7" />
                </svg>
              </button>

              {isExpanded && (
                <div className="flex flex-col gap-3 px-4 pb-4" style={{ animation: "slide-in-up 0.2s ease-out" }}>
                  <p className="text-xs leading-relaxed text-foreground/70">{section.content}</p>

                  {section.diagram && (
                    <div className="rounded-md border border-border/20 bg-background/60 px-4 py-3">
                      <div className="font-mono text-sm font-bold tracking-widest text-mesh-cyan text-center">
                        {section.diagram}
                      </div>
                      <p className="mt-1.5 text-center text-[10px] text-muted-foreground">{section.diagramLabel}</p>
                    </div>
                  )}

                  {section.details && (
                    <div className="grid gap-1.5">
                      {section.details.map((detail) => (
                        <div key={detail.label} className="flex items-start gap-2 rounded border border-border/10 bg-background/40 px-3 py-2">
                          <span className={`mt-1 h-1.5 w-1.5 shrink-0 rounded-full ${dotColorMap[section.accent]}`} />
                          <div className="flex flex-col">
                            <span className="text-[10px] font-semibold text-foreground/60 uppercase tracking-wider">{detail.label}</span>
                            <span className="text-xs text-foreground/80">{detail.value}</span>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}

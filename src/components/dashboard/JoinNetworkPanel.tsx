export function JoinNetworkPanel() {
  return (
    <div className="mesh-card-glow flex flex-col items-center gap-4 text-center">
      <h2 className="text-sm font-semibold text-foreground">Join MeshLink Network</h2>
      <p className="text-xs text-muted-foreground max-w-xs">
        Scan the QR code to join the MeshLink network. Your phone becomes a relay node in the decentralized mesh.
      </p>

      {/* QR Code placeholder */}
      <div className="relative flex h-36 w-36 items-center justify-center rounded-lg border border-border/30 bg-secondary/40">
        <svg viewBox="0 0 100 100" className="h-28 w-28 text-foreground/80">
          {/* Simplified QR pattern */}
          <rect x="5" y="5" width="25" height="25" rx="2" fill="currentColor" opacity="0.9" />
          <rect x="70" y="5" width="25" height="25" rx="2" fill="currentColor" opacity="0.9" />
          <rect x="5" y="70" width="25" height="25" rx="2" fill="currentColor" opacity="0.9" />
          <rect x="10" y="10" width="15" height="15" rx="1" fill="hsl(222,44%,9%)" />
          <rect x="75" y="10" width="15" height="15" rx="1" fill="hsl(222,44%,9%)" />
          <rect x="10" y="75" width="15" height="15" rx="1" fill="hsl(222,44%,9%)" />
          <rect x="14" y="14" width="7" height="7" fill="currentColor" opacity="0.9" />
          <rect x="79" y="14" width="7" height="7" fill="currentColor" opacity="0.9" />
          <rect x="14" y="79" width="7" height="7" fill="currentColor" opacity="0.9" />
          {/* Data dots */}
          {[35, 42, 49, 56, 63].map((x) =>
            [35, 42, 49, 56, 63, 70, 77, 84].map((y) => (
              <rect
                key={`${x}-${y}`}
                x={x}
                y={y}
                width={5}
                height={5}
                fill="currentColor"
                opacity={Math.random() > 0.4 ? 0.8 : 0}
              />
            ))
          )}
          {[5, 12, 19, 26, 33].map((x) =>
            [35, 42, 49, 56, 63].map((y) => (
              <rect
                key={`b${x}-${y}`}
                x={x}
                y={y}
                width={5}
                height={5}
                fill="currentColor"
                opacity={Math.random() > 0.5 ? 0.7 : 0}
              />
            ))
          )}
        </svg>
        {/* Corner accents */}
        <div className="absolute -left-0.5 -top-0.5 h-3 w-3 border-l-2 border-t-2 border-mesh-blue rounded-tl" />
        <div className="absolute -right-0.5 -top-0.5 h-3 w-3 border-r-2 border-t-2 border-mesh-blue rounded-tr" />
        <div className="absolute -bottom-0.5 -left-0.5 h-3 w-3 border-b-2 border-l-2 border-mesh-blue rounded-bl" />
        <div className="absolute -bottom-0.5 -right-0.5 h-3 w-3 border-b-2 border-r-2 border-mesh-blue rounded-br" />
      </div>

      <button className="rounded-md border border-border/20 bg-primary/10 px-4 py-2 text-sm font-medium text-mesh-blue transition-colors hover:bg-primary/20">
        Generate New QR Code
      </button>
    </div>
  );
}

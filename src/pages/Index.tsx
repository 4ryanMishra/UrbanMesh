import { TopNav } from "@/components/dashboard/TopNav";
import { MetricsPanel } from "@/components/dashboard/MetricsPanel";
import { MeshVisualization } from "@/components/dashboard/MeshVisualization";
import { NodeStatusPanel } from "@/components/dashboard/NodeStatusPanel";
import { MessageLog } from "@/components/dashboard/MessageLog";
import { DisasterPanel } from "@/components/dashboard/DisasterPanel";
import { JoinNetworkPanel } from "@/components/dashboard/JoinNetworkPanel";
import { TechExplanationPanel } from "@/components/dashboard/TechExplanationPanel";

const Index = () => {
  return (
    <div className="min-h-screen bg-background p-4 flex flex-col gap-4">
      <title>MeshLink Command Dashboard</title>
      <meta name="description" content="Real-time mesh network monitoring dashboard for decentralized disaster communication" />

      <TopNav />
      <MetricsPanel />

      {/* Main grid: Visualization + Side panels */}
      <div className="grid grid-cols-12 gap-4 flex-1">
        <div className="col-span-8 flex flex-col gap-4">
          <MeshVisualization />
          <div className="grid grid-cols-2 gap-4">
            <MessageLog />
            <DisasterPanel />
          </div>
        </div>

        <div className="col-span-4 flex flex-col gap-4">
          <NodeStatusPanel />
          <JoinNetworkPanel />
        </div>
      </div>

      {/* Technical Documentation */}
      <TechExplanationPanel />

      {/* Footer */}
      <div className="mesh-card flex items-center justify-between px-6 py-2">
        <span className="text-[10px] font-mono text-muted-foreground">
          MeshLink v2.4.1 • Decentralized Communication Protocol
        </span>
        <span className="text-[10px] font-mono text-muted-foreground">
          WiFi Direct • Multi-Hop Routing • P2P Mesh
        </span>
      </div>
    </div>
  );
};

export default Index;

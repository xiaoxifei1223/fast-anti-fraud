export interface Transaction {
  txn_id: string;
  account_id: string;
  amount: number;
  merchant: string;
  device_id: string;
  ip: string;
  location: string;
  timestamp: string;
  velocity_1h: number;
  time?: number;
  v1?: number;
  v2?: number;
  v3?: number;
  v4?: number;
  v5?: number;
  v6?: number;
  v7?: number;
  v8?: number;
  v9?: number;
  v10?: number;
  v11?: number;
  v12?: number;
  v13?: number;
  v14?: number;
  v15?: number;
  v16?: number;
  v17?: number;
  v18?: number;
  v19?: number;
  v20?: number;
  v21?: number;
  v22?: number;
  v23?: number;
  v24?: number;
  v25?: number;
  v26?: number;
  v27?: number;
  v28?: number;
  l1_score?: number;
  l1_action?: string;
  l1_reasoning?: string | null;
  l2_score?: number | null;
  l2_action?: string | null;
  l2_reasoning?: string | null;
  final_action?: string;
}

export interface DetectionResult {
  txn_id: string;
  l1_score: number;
  l1_action: string;
  l1_reasoning: string | null;
  l2_score: number | null;
  l2_action: string | null;
  l2_reasoning: string | null;
  final_action: string;
}

export interface GraphNode {
  id: string;
  name: string;
  category: string;
  community: number;
  symbolSize: number;
}

export interface GraphLink {
  source: string;
  target: string;
  relation: string;
}

export interface ReviewReport {
  date: string;
  analyzed: number;
  nodes: number;
  edges: number;
  communities: number;
  suspicious: Array<{
    id: number;
    members: string[];
    fraud_rate: number;
  }>;
  graph: {
    nodes: GraphNode[];
    links: GraphLink[];
  };
  steps: string[];
}

export interface RedTeamResult {
  success: boolean;
  rounds?: number;
  conversation: Array<{
    round: number;
    attack: string;
    defense: {
      score: number;
      action: string;
    };
  }>;
  bypass_reason?: string;
  recommendations?: string[];
}

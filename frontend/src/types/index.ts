/** API types matching backend schemas */

export interface DetectionResult {
  bbox: number[];
  confidence: number;
  class_name: string;
  vehicle_type?: string;
  class_id?: number;
  raw_class?: string;
  canonical_class?: string;
  is_person?: boolean;
  is_rider?: boolean;
  has_helmet?: boolean;
  has_seatbelt?: boolean;
  plate_number?: string;
}

export interface ViolationData {
  violation: boolean;
  type: string;
  confidence: number;
  reason: string;
  timestamp: string;
  vehicle_id: string;
  vehicle_type: string;
  plate_number: string;
  severity: string;
  fine_amount: number;
  bbox: number[] | null;
  rider_count: number;
}

export interface AnalysisResponse {
  success: boolean;
  image_id: string;
  timestamp: string;
  processing_time_ms: number;
  vehicles_detected: number;
  people_detected: number;
  violations_found: number;
  vehicle_detections: DetectionResult[];
  people_detections: DetectionResult[];
  helmet_detections: DetectionResult[];
  seatbelt_detections: DetectionResult[];
  violations: ViolationData[];
  evidence: Record<string, unknown> | null;
  plate_numbers: string[];
}

export interface ViolationRecord {
  id: string;
  violation_type: string;
  confidence: number;
  reason: string;
  timestamp: string;
  vehicle_type: string;
  plate_number: string;
  image_path: string;
  metadata: Record<string, unknown>;
}

export interface AnalyticsData {
  total_violations: number;
  today_violations: number;
  violation_distribution: Record<string, number>;
  vehicle_distribution: Record<string, number>;
  confidence_stats: { avg: number; min: number; max: number };
  recent_violations: ViolationRecord[];
  hourly_trend: { hour: number; count: number }[];
  daily_trend: { date: string; count: number }[];
}

export interface ModelHealth {
  initialized: boolean;
  models: Record<string, {
    name: string;
    loaded: boolean;
    model_path: string;
    classes: Record<string, string>;
    confidence_threshold: number;
    num_classes?: number;
    raw_classes?: number;
    canonical_classes?: string[];
  }>;
  load_times: Record<string, number>;
}

export interface SystemStatus {
  status: string;
  uptime_seconds: number;
  models_loaded: boolean;
  database_connected: boolean;
  total_violations: number;
  total_evidence: number;
  disk_usage_mb: number;
}

export type ViolationType =
  | 'helmet_violation'
  | 'seatbelt_violation'
  | 'triple_riding'
  | 'wrong_side_driving'
  | 'stop_line_violation'
  | 'red_light_violation'
  | 'illegal_parking';

export const VIOLATION_LABELS: Record<string, string> = {
  helmet_violation: 'Helmet Violation',
  seatbelt_violation: 'Seatbelt Violation',
  triple_riding: 'Triple Riding',
  wrong_side_driving: 'Wrong-Side Driving',
  stop_line_violation: 'Stop Line Violation',
  red_light_violation: 'Red Light Violation',
  illegal_parking: 'Illegal Parking',
};

export const SEVERITY_COLORS: Record<string, string> = {
  critical: '#ef4444',
  high: '#f59e0b',
  medium: '#3b82f6',
  low: '#10b981',
};

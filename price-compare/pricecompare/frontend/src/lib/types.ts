export interface Offer {
  vendor: string;
  unitPrice: number;
  currency: string;
  moq: number;
  multiples: number;
  leadTimeDays?: number | null;
  stock?: number | null;
  shippingCost?: number | null;
  landedCost?: number | null;
}

export interface CompareRow {
  mpn: string;
  quantity: number;
  bestVendor?: string | null;
  bestTotalCost?: number | null;
  offers: Offer[];
}

export interface CompareResult {
  generatedAt: string;
  rows: CompareRow[];
}

export interface BomLine {
  lineNo: number;
  mpn: string;
  quantity: number;
  reference?: string | null;
}

export interface BomUploadResponse {
  bomId: string;
  lines: BomLine[];
}

export interface CadJob {
  id: string;
  filename: string;
  vendor: string;
  material: string;
  process: string;
  quantity: number;
  status: string;
  quoteId?: string | null;
  quoteUrl?: string | null;
  totalPrice?: number | null;
  currency?: string | null;
  leadTimeDays?: number | null;
  createdAt: string;
  updatedAt: string;
}

export interface CadJobUploadResponse {
  jobId: string;
  status: string;
}

export interface CadVendor {
  name: string;
  supportsCad: boolean;
  materials: string[];
  processes: string[];
}


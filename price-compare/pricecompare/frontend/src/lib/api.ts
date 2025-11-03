import {
  BomUploadResponse,
  CadJob,
  CadJobUploadResponse,
  CadVendor,
  CompareResult
} from "./types";

const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL?.replace(/\/$/, "") ?? "http://localhost:8000";

async function handleResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    let detail = response.statusText;
    try {
      const payload = await response.json();
      detail = payload.detail ?? JSON.stringify(payload);
    } catch {
      const text = await response.text();
      if (text) {
        detail = text;
      }
    }
    throw new Error(detail);
  }
  return response.json() as Promise<T>;
}

export async function uploadBom(file: File): Promise<BomUploadResponse> {
  const formData = new FormData();
  formData.append("file", file, file.name);
  const response = await fetch(`${API_BASE_URL}/bom/upload`, {
    method: "POST",
    body: formData
  });
  return handleResponse<BomUploadResponse>(response);
}

export async function compareBom(bomId: string): Promise<CompareResult> {
  const response = await fetch(`${API_BASE_URL}/bom/${bomId}/compare`);
  return handleResponse<CompareResult>(response);
}

type CadUploadParams = {
  file: File;
  vendor: string;
  material: string;
  process: string;
  quantity: number;
};

export async function uploadCadModel(params: CadUploadParams): Promise<CadJobUploadResponse> {
  const formData = new FormData();
  formData.append("file", params.file, params.file.name);
  formData.append("vendor", params.vendor);
  formData.append("material", params.material);
  formData.append("process", params.process);
  formData.append("quantity", String(params.quantity));

  const response = await fetch(`${API_BASE_URL}/cad/upload`, {
    method: "POST",
    body: formData
  });
  return handleResponse<CadJobUploadResponse>(response);
}

export async function getCadJob(jobId: string): Promise<CadJob> {
  const response = await fetch(`${API_BASE_URL}/cad/${jobId}`);
  return handleResponse<CadJob>(response);
}

export async function listCadVendors(): Promise<CadVendor[]> {
  const response = await fetch(`${API_BASE_URL}/cad/vendors`);
  return handleResponse<CadVendor[]>(response);
}


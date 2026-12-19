import { apiRequest } from "@/lib/api";

export type HealthResponse = {
  status: "ok";
  service: string;
  environment: string;
};

export function getApiHealth(signal?: AbortSignal) {
  return apiRequest<HealthResponse>("/api/v1/health", { signal });
}

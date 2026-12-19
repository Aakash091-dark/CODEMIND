"use client";

import { useEffect, useState } from "react";
import { getApiHealth, type HealthResponse } from "@/services/health";

type ApiHealthState =
  | { status: "loading" }
  | { status: "healthy"; data: HealthResponse }
  | { status: "error"; message: string };

export function useApiHealth(): ApiHealthState {
  const [state, setState] = useState<ApiHealthState>({ status: "loading" });

  useEffect(() => {
    const controller = new AbortController();
    getApiHealth(controller.signal).then(
      (data) => setState({ status: "healthy", data }),
      (error: unknown) => {
        if (controller.signal.aborted) return;
        setState({
          status: "error",
          message: error instanceof Error ? error.message : "The API health check failed."
        });
      }
    );

    return () => controller.abort();
  }, []);

  return state;
}

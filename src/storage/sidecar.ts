import { isTauriRuntime } from "./storage";

export interface EngineRpcResult {
  installed: boolean;
  ok: boolean;
  payload: unknown;
  message: string;
}

export async function callEngineRpc(
  method: "engine.version" | "ingest" | "compile" | "validate" | "report" | "approve",
  params: Record<string, unknown> = {}
): Promise<EngineRpcResult> {
  if (!isTauriRuntime()) {
    return {
      installed: false,
      ok: false,
      payload: null,
      message:
        "Running in browser preview. The Python Scripted engine sidecar requires the Tauri desktop app.",
    };
  }
  try {
    const mod = await import("@tauri-apps/api/core");
    return await mod.invoke<EngineRpcResult>("run_engine_rpc", { method, params });
  } catch (err) {
    return {
      installed: false,
      ok: false,
      payload: null,
      message: err instanceof Error ? err.message : String(err),
    };
  }
}

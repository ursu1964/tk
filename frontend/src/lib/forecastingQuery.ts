export type ForecastingPresetCode = "cascade_failure" | "silent_degradation" | "false_positive_storm";

export type ForecastingQueryState = {
  incidentId: string | null;
  scenarioCode: ForecastingPresetCode;
  scenarioDescription: string;
  steps: number;
  chaosIntensity: number;
  predictiveRunId: string | null;
  tenantId: string;
};

const presetCodes = new Set<ForecastingPresetCode>(["cascade_failure", "silent_degradation", "false_positive_storm"]);

function asPresetCode(value: string | null): ForecastingPresetCode {
  if (value && presetCodes.has(value as ForecastingPresetCode)) {
    return value as ForecastingPresetCode;
  }
  return "cascade_failure";
}

function asNumber(value: string | null, fallback: number): number {
  if (value == null || value.trim() === "") return fallback;
  const parsed = Number(value);
  return Number.isFinite(parsed) ? parsed : fallback;
}

export function readForecastingQueryState(searchParams: URLSearchParams): ForecastingQueryState {
  return {
    incidentId: searchParams.get("incidentId"),
    scenarioCode: asPresetCode(searchParams.get("scenarioCode")),
    scenarioDescription: searchParams.get("scenarioDescription") ?? "",
    steps: asNumber(searchParams.get("steps"), 8),
    chaosIntensity: asNumber(searchParams.get("chaosIntensity"), 0.55),
    predictiveRunId: searchParams.get("predictiveRunId"),
    tenantId: searchParams.get("tenant_id") ?? searchParams.get("tenantId") ?? "default",
  };
}

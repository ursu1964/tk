export type MarlAnalysisRunState = {
  runStatus: "idle" | "queued" | "running" | "completed" | "failed";
  validationStatus: "idle" | "pending" | "valid" | "invalid";
  hasPartialResult?: boolean;
  hasMarlProjection?: boolean;
};

export const marlSelectors = {
  canShowMarlTabs: (state: MarlAnalysisRunState) =>
    (state.runStatus === "completed" || !!state.hasPartialResult) && !!state.hasMarlProjection,

  canRequestMarlShadowRun: (state: MarlAnalysisRunState) =>
    state.runStatus === "completed" && state.validationStatus === "valid",
};


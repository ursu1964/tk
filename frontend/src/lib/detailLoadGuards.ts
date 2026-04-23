export function hasRouteId(routeId: string | null | undefined): routeId is string {
  return typeof routeId === "string" && routeId.trim().length > 0;
}

export function missingRouteIdMessage(entityName: string): string {
  return `${entityName} id is missing.`;
}

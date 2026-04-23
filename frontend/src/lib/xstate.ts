export type MachineConfig<TContext = unknown> = {
  id: string;
  context?: TContext;
  initial: string;
  states: Record<string, any>;
};

export function createMachine<TContext>(config: any): MachineConfig<TContext> {
  return config;
}

export function assign<TContext, TEvent = unknown>(
  assignment:
    | Partial<TContext>
    | ((context: TContext, event: TEvent) => Partial<TContext>),
): { type: "assign"; assignment: typeof assignment } {
  return {
    type: "assign",
    assignment,
  };
}

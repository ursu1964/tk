export type TicketingHistoryEntry = {
  status?: string | null;
  timestamp?: string | null;
  note?: string | null;
};

export type TicketingContext = {
  source?: string | null;
  source_system?: string | null;
  ticket_number?: string | null;
  external_state?: string | null;
  priority?: number | null;
  assignment_group?: string | null;
  assignee?: string | null;
  sync_status?: string | null;
  summary?: string | null;
  business_effect?: string | null;
  history?: TicketingHistoryEntry[];
};

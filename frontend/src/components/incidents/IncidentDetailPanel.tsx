import type { IncidentDetailRead } from "../../types/incident";

type Props = {
  incident: IncidentDetailRead;
};

export default function IncidentDetailPanel({ incident }: Props) {
  return (
    <div className="space-y-6">
      <div className="rounded-2xl border bg-white p-6">
        <h2 className="mb-4 text-xl font-semibold">{incident.number}</h2>

        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3">
          <div>
            <div className="text-xs uppercase text-gray-500">Priority</div>
            <div>{incident.priority ?? "N/A"}</div>
          </div>
          <div>
            <div className="text-xs uppercase text-gray-500">State</div>
            <div>{incident.state ?? "N/A"}</div>
          </div>
          <div>
            <div className="text-xs uppercase text-gray-500">Incident State</div>
            <div>{incident.incident_state ?? "N/A"}</div>
          </div>
          <div>
            <div className="text-xs uppercase text-gray-500">Category</div>
            <div>{incident.category ?? "N/A"}</div>
          </div>
          <div>
            <div className="text-xs uppercase text-gray-500">Subcategory</div>
            <div>{incident.subcategory ?? "N/A"}</div>
          </div>
          <div>
            <div className="text-xs uppercase text-gray-500">CMDB CI</div>
            <div>{incident.cmdb_ci ?? "N/A"}</div>
          </div>
          <div>
            <div className="text-xs uppercase text-gray-500">Business Service</div>
            <div>{incident.business_service ?? "N/A"}</div>
          </div>
          <div>
            <div className="text-xs uppercase text-gray-500">Service Offering</div>
            <div>{incident.service_offering ?? "N/A"}</div>
          </div>
          <div>
            <div className="text-xs uppercase text-gray-500">Assigned To</div>
            <div>{incident.assigned_to ?? "N/A"}</div>
          </div>
          <div>
            <div className="text-xs uppercase text-gray-500">Assignment Group</div>
            <div>{incident.assignment_group ?? "N/A"}</div>
          </div>
          <div>
            <div className="text-xs uppercase text-gray-500">Correlation ID</div>
            <div>{incident.correlation_id ?? "N/A"}</div>
          </div>
          <div>
            <div className="text-xs uppercase text-gray-500">Source System</div>
            <div>{incident.u_source_system ?? "N/A"}</div>
          </div>
        </div>
      </div>

      <div className="rounded-2xl border bg-white p-6">
        <h3 className="mb-3 text-lg font-semibold">Description</h3>
        <div className="space-y-4">
          <div>
            <div className="text-xs uppercase text-gray-500">Short Description</div>
            <div>{incident.short_description ?? "N/A"}</div>
          </div>
          <div>
            <div className="text-xs uppercase text-gray-500">Description</div>
            <div className="whitespace-pre-wrap">{incident.description ?? "N/A"}</div>
          </div>
          <div>
            <div className="text-xs uppercase text-gray-500">Comments</div>
            <div className="whitespace-pre-wrap">{incident.comments ?? "N/A"}</div>
          </div>
          <div>
            <div className="text-xs uppercase text-gray-500">Work Notes</div>
            <div className="whitespace-pre-wrap">{incident.work_notes ?? "N/A"}</div>
          </div>
        </div>
      </div>

      <div className="rounded-2xl border bg-white p-6">
        <h3 className="mb-3 text-lg font-semibold">Timing and Closure</h3>
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3">
          <div>
            <div className="text-xs uppercase text-gray-500">Opened At</div>
            <div>{incident.opened_at ? new Date(incident.opened_at).toLocaleString() : "N/A"}</div>
          </div>
          <div>
            <div className="text-xs uppercase text-gray-500">Resolved At</div>
            <div>{incident.resolved_at ? new Date(incident.resolved_at).toLocaleString() : "N/A"}</div>
          </div>
          <div>
            <div className="text-xs uppercase text-gray-500">Closed At</div>
            <div>{incident.closed_at ? new Date(incident.closed_at).toLocaleString() : "N/A"}</div>
          </div>
          <div>
            <div className="text-xs uppercase text-gray-500">SLA Due</div>
            <div>{incident.sla_due ? new Date(incident.sla_due).toLocaleString() : "N/A"}</div>
          </div>
          <div>
            <div className="text-xs uppercase text-gray-500">Due Date</div>
            <div>{incident.due_date ? new Date(incident.due_date).toLocaleString() : "N/A"}</div>
          </div>
          <div>
            <div className="text-xs uppercase text-gray-500">Close Code</div>
            <div>{incident.close_code ?? "N/A"}</div>
          </div>
        </div>
      </div>

      <div className="rounded-2xl border bg-white p-6">
        <h3 className="mb-3 text-lg font-semibold">Topology and Diagnostics</h3>
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3">
          <div>
            <div className="text-xs uppercase text-gray-500">Business Duration</div>
            <div>{incident.business_duration ?? "N/A"}</div>
          </div>
          <div>
            <div className="text-xs uppercase text-gray-500">Calendar Duration</div>
            <div>{incident.calendar_duration ?? "N/A"}</div>
          </div>
          <div>
            <div className="text-xs uppercase text-gray-500">Parent Incident</div>
            <div>{incident.parent_incident ?? "N/A"}</div>
          </div>
          <div>
            <div className="text-xs uppercase text-gray-500">Problem ID</div>
            <div>{incident.problem_id ?? "N/A"}</div>
          </div>
          <div>
            <div className="text-xs uppercase text-gray-500">Change Request</div>
            <div>{incident.change_request ?? "N/A"}</div>
          </div>
          <div>
            <div className="text-xs uppercase text-gray-500">Caused By</div>
            <div>{incident.caused_by ?? "N/A"}</div>
          </div>
          <div className="xl:col-span-3">
            <div className="text-xs uppercase text-gray-500">Related Records</div>
            <div className="whitespace-pre-wrap">{incident.related_records ?? "N/A"}</div>
          </div>
        </div>
      </div>

      <div className="rounded-2xl border bg-white p-6">
        <h3 className="mb-3 text-lg font-semibold">Execution Context</h3>
        {incident.execution_context ? (
          <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3">
            <div>
              <div className="text-xs uppercase text-gray-500">Environment</div>
              <div>{incident.execution_context.environment ?? "unknown"}</div>
            </div>
            <div>
              <div className="text-xs uppercase text-gray-500">Priority</div>
              <div>{incident.execution_context.priority ?? "N/A"}</div>
            </div>
            <div>
              <div className="text-xs uppercase text-gray-500">Correlation ID</div>
              <div>{incident.execution_context.correlation_id ?? "N/A"}</div>
            </div>
            <div>
              <div className="text-xs uppercase text-gray-500">CMDB CI</div>
              <div>{incident.execution_context.cmdb_ci ?? "N/A"}</div>
            </div>
            <div>
              <div className="text-xs uppercase text-gray-500">Related Servers</div>
              <div>{incident.execution_context.related_servers.length}</div>
            </div>
            <div>
              <div className="text-xs uppercase text-gray-500">Related Applications</div>
              <div>{incident.execution_context.related_applications.length}</div>
            </div>
            <div className="xl:col-span-3">
              <div className="text-xs uppercase text-gray-500">Related Events</div>
              <div>{incident.execution_context.related_events.length}</div>
            </div>
          </div>
        ) : (
          <div className="text-sm text-gray-500">No execution context available.</div>
        )}
      </div>
    </div>
  );
}

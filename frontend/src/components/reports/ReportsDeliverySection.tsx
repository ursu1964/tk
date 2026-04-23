import DeliveryChannelsCard from "./DeliveryChannelsCard";
import DeliveryExecutionCard from "./DeliveryExecutionCard";
import DeliveryLogsTable from "./DeliveryLogsTable";
import DeliveryMetricsCard from "./DeliveryMetricsCard";
import DeliveryTraceabilityCard from "./DeliveryTraceabilityCard";
import OutboundDeliveryCard from "./OutboundDeliveryCard";
import PortalPublishCard from "./PortalPublishCard";
import NotificationTemplatesCard from "./NotificationTemplatesCard";
import RetryQueueCard from "./RetryQueueCard";
import RetryHealthCard from "./RetryHealthCard";
import PublishedLinksCard from "./PublishedLinksCard";
import ProviderStatusCard from "./ProviderStatusCard";
import RecipientGroupsCard from "./RecipientGroupsCard";
import ReleaseHistoryCard from "./ReleaseHistoryCard";
import ObservabilitySummaryCard from "./ObservabilitySummaryCard";
import type { ReportDeliveryPlane, ReportOutboundPlane } from "../../types/report";

type Props = {
  activeSnapshotId: string | null;
  deliveryPlane: ReportDeliveryPlane | null;
  deliveryPlaneError: string | null;
  outboundPlane: ReportOutboundPlane | null;
  outboundPlaneError: string | null;
  onLoadDeliveryPlane: () => void;
  onDeliver: () => void;
  onLoadOutboundPlane: () => void;
  onLoadOutboundMetrics: () => void;
  onQueueEmail: () => void;
  onPublishPortal: () => void;
  onSendEmail: (jobId: string, recipients: string[]) => void;
};

export default function ReportsDeliverySection({
  activeSnapshotId,
  deliveryPlane,
  deliveryPlaneError,
  outboundPlane,
  outboundPlaneError,
  onLoadDeliveryPlane,
  onDeliver,
  onLoadOutboundPlane,
  onLoadOutboundMetrics,
  onQueueEmail,
  onPublishPortal,
  onSendEmail,
}: Props) {
  return (
    <>
      <section className="report-section rounded-2xl border bg-white p-5 shadow-sm">
        <div className="flex flex-wrap gap-3">
          <button className="rounded-xl border px-4 py-2 text-sm font-medium" onClick={onLoadDeliveryPlane}>
            Load Delivery Plane
          </button>
          <button className="rounded-xl border px-4 py-2 text-sm font-medium" onClick={onDeliver}>
            Deliver Snapshot
          </button>
          <div className="self-center text-sm text-gray-500">
            {activeSnapshotId ? `Snapshot ${activeSnapshotId}` : "No saved snapshot yet"}
          </div>
        </div>
      </section>

      {deliveryPlaneError && (
        <div className="rounded-2xl border border-amber-300 bg-amber-50 p-4 text-sm text-amber-900">
          Delivery-plane warning: {deliveryPlaneError}
        </div>
      )}

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
        <DeliveryChannelsCard items={deliveryPlane?.available_channels ?? []} />
        <RecipientGroupsCard items={deliveryPlane?.recipient_groups ?? []} />
      </div>

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
        <ReleaseHistoryCard items={deliveryPlane?.release_history ?? []} />
        <DeliveryTraceabilityCard items={deliveryPlane?.traceability_summary ?? []} />
      </div>

      <DeliveryLogsTable items={deliveryPlane?.delivery_logs ?? []} />

      <section className="report-section rounded-2xl border bg-white p-5 shadow-sm">
        <div className="flex flex-wrap gap-3">
          <button className="rounded-xl border px-4 py-2 text-sm font-medium" onClick={onLoadOutboundPlane}>
            Load Outbound Plane
          </button>
          <button className="rounded-xl border px-4 py-2 text-sm font-medium" onClick={onLoadOutboundMetrics}>
            Load Metrics
          </button>
          <button className="rounded-xl border px-4 py-2 text-sm font-medium" onClick={onQueueEmail}>
            Queue Email
          </button>
          <button className="rounded-xl border px-4 py-2 text-sm font-medium" onClick={onPublishPortal}>
            Publish to Portal
          </button>
          <div className="self-center text-sm text-gray-500">
            {activeSnapshotId ? `Snapshot ${activeSnapshotId}` : "No saved snapshot yet"}
          </div>
        </div>
      </section>

      {outboundPlaneError && (
        <div className="rounded-2xl border border-amber-300 bg-amber-50 p-4 text-sm text-amber-900">
          Outbound warning: {outboundPlaneError}
        </div>
      )}

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
        <OutboundDeliveryCard items={outboundPlane?.outbound_jobs ?? []} />
        <PortalPublishCard items={outboundPlane?.publish_records ?? []} />
      </div>

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
        <NotificationTemplatesCard items={outboundPlane?.templates ?? []} />
        <RetryQueueCard items={outboundPlane?.outbound_jobs ?? []} onSend={onSendEmail} />
      </div>

      <PublishedLinksCard items={outboundPlane?.summary ?? []} />

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
        <DeliveryMetricsCard data={outboundPlane?.metrics ?? null} />
        <RetryHealthCard items={outboundPlane?.outbound_jobs ?? []} />
      </div>

      <div className="grid grid-cols-1 gap-6 xl:grid-cols-2">
        <DeliveryExecutionCard items={outboundPlane?.executions ?? []} />
        <ProviderStatusCard providerName={outboundPlane?.executions?.[0]?.provider ?? "configured provider"} />
      </div>

      <ObservabilitySummaryCard items={outboundPlane?.summary ?? []} />
    </>
  );
}

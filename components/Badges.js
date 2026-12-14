// Small labels used in request lists

const statusStyle = {
  PENDING: "bg-frost text-ink",
  APPROVED: "bg-hill/15 text-hill",
  DISPATCHED: "bg-hill text-white",
  DELIVERED: "bg-ink text-white",
  REJECTED: "bg-line text-ink/70",
};

export function StatusBadge({ status }) {
  const text = status.charAt(0) + status.slice(1).toLowerCase();
  return (
    <span className={`rounded px-2 py-0.5 text-sm font-semibold ${statusStyle[status]}`}>
      {text}
    </span>
  );
}

// Red is used only for Emergency
export function UrgencyTag({ urgency }) {
  return urgency === "EMERGENCY" ? (
    <span className="font-extrabold text-signal">Emergency</span>
  ) : (
    <span className="text-ink/70">Normal</span>
  );
}

export function ColdChainTag() {
  return (
    <span className="rounded bg-frost px-2 py-0.5 text-xs font-semibold text-hill">
      Cold chain
    </span>
  );
}
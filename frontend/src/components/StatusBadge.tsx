"use client";

type StatusVariant =
  | "PENDING"
  | "CONFIRMED"
  | "IN_PROGRESS"
  | "COMPLETED"
  | "CANCELLED";

interface StatusBadgeProps {
  status: StatusVariant;
  className?: string;
}

const statusStyles: Record<StatusVariant, string> = {
  PENDING: "bg-yellow-100 text-yellow-800",
  CONFIRMED: "bg-blue-100 text-blue-800",
  IN_PROGRESS: "bg-purple-100 text-purple-800",
  COMPLETED: "bg-green-100 text-green-800",
  CANCELLED: "bg-red-100 text-red-800",
};

export function StatusBadge({ status, className }: StatusBadgeProps) {
  return (
    <span
      className={`px-2.5 py-0.5 rounded text-xs font-medium ${statusStyles[status]} ${className || ""}`}
    >
      {status}
    </span>
  );
}

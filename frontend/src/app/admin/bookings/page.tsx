"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { StatusBadge } from "@/components/StatusBadge";
import { LoadingState, EmptyState, ErrorMessage } from "@/components/Feedback";
import { DataTable } from "@/components/DataTable";
import type { Booking } from "@/types";

const statusTransitions: Record<string, string[]> = {
  PENDING: ["CONFIRMED", "CANCELLED"],
  CONFIRMED: ["IN_PROGRESS", "CANCELLED"],
  IN_PROGRESS: ["COMPLETED"],
  COMPLETED: [],
  CANCELLED: [],
};

export default function AdminBookingsPage() {
  const [bookings, setBookings] = useState<Booking[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [filterStatus, setFilterStatus] = useState("");

  useEffect(() => {
    async function fetchBookings() {
      try {
        const res = await api.get<{ items: Booking[] }>("/admin/bookings/", {
          params: { status: filterStatus || undefined },
        });
        setBookings(res.data.items);
      } catch (err: unknown) {
        const message = err instanceof Error ? err.message : "Failed to load bookings";
        setError(message);
      } finally {
        setLoading(false);
      }
    }
    fetchBookings();
  }, [filterStatus]);

  async function handleStatusChange(id: string, newStatus: string) {
    try {
      const res = await api.put(`/admin/bookings/${id}/status`, {
        status: newStatus,
      });
      setBookings(bookings.map((b) => (b.id === id ? res.data : b)));
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : "Failed to update status";
      setError(message);
    }
  }

  const columns = [
    { key: "id", label: "Booking ID" },
    { key: "service", label: "Service" },
    { key: "date", label: "Date" },
    { key: "price", label: "Total" },
    { key: "status", label: "Status" },
    { key: "actions", label: "Actions" },
  ];

  if (loading) return <LoadingState />;
  if (error) return <ErrorMessage message={error} />;

  return (
    <div className="max-w-7xl mx-auto">
      <div className="flex flex-col lg:flex-row justify-between items-start lg:items-center mb-6 gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Booking Management</h1>
          <p className="text-gray-500">View and manage all customer bookings</p>
        </div>
        <div className="flex items-end gap-4">
          <label className="text-sm font-medium text-gray-700">Filter by Status:</label>
          <select
            value={filterStatus}
            onChange={(e) => setFilterStatus(e.target.value)}
            className="border rounded-md px-3 py-2 text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500 bg-white"
          >
            <option value="">All</option>
            <option value="PENDING">PENDING</option>
            <option value="CONFIRMED">CONFIRMED</option>
            <option value="IN_PROGRESS">IN_PROGRESS</option>
            <option value="COMPLETED">COMPLETED</option>
            <option value="CANCELLED">CANCELLED</option>
          </select>
        </div>
      </div>

      {error && <ErrorMessage message={error} />}

      {bookings.length === 0 ? (
        <EmptyState message="No bookings found." />
      ) : (
        <div className="bg-white border border-gray-200 rounded-lg shadow-sm overflow-hidden">
          <DataTable
            columns={columns}
            data={bookings}
            renderCell={(item, key) => {
              switch (key) {
                case "id":
                  return <span className="text-gray-900 font-medium">#{item.id.slice(0, 8)}</span>;
                case "service":
                  return <span className="text-gray-700">#{item.service_id.slice(0, 8)}</span>;
                case "date":
                  return (
                    <span className="text-gray-700 text-sm">
                      {new Date(item.booking_date).toLocaleString()}
                    </span>
                  );
                case "price":
                  return <span className="text-gray-900">${item.total_price}</span>;
                case "status":
                  return (
                    <StatusBadge
                      status={item.status as
                        | "PENDING"
                        | "CONFIRMED"
                        | "IN_PROGRESS"
                        | "COMPLETED"
                        | "CANCELLED"}
                    />
                  );
                case "actions":
                  return (
                    <select
                      className="border rounded-md px-2 py-1 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 bg-white"
                      value={item.status}
                      onChange={(e) => handleStatusChange(item.id, e.target.value)}
                    >
                      {["PENDING", "CONFIRMED", "IN_PROGRESS", "COMPLETED", "CANCELLED"].map((s) => (
                        <option key={s} value={s}>
                          {s}
                        </option>
                      ))}
                    </select>
                  );
                default:
                  return null;
              }
            }}
            emptyMessage="No bookings found."
          />
        </div>
      )}
    </div>
  );
}

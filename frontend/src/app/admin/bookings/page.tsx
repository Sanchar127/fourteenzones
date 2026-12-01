"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { StatusBadge } from "@/components/StatusBadge";
import { LoadingState, EmptyState, ErrorMessage } from "@/components/Feedback";
import type { Booking } from "@/types";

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

  const handleStatusChange = async (id: string, newStatus: string) => {
    try {
      const res = await api.put(`/admin/bookings/${id}/status`, {
        status: newStatus,
      });
      setBookings(bookings.map((b) => (b.id === id ? res.data : b)));
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : "Failed to update status";
      setError(message);
    }
  };

  const statusTransitions: Record<string, string[]> = {
    PENDING: ["CONFIRMED", "CANCELLED"],
    CONFIRMED: ["IN_PROGRESS", "CANCELLED"],
    IN_PROGRESS: ["COMPLETED"],
    COMPLETED: [],
    CANCELLED: [],
  };

  if (loading) return <LoadingState />;
  if (error) return <ErrorMessage message={error} />;

  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Booking Management</h1>
        <div className="flex gap-2">
          <button
            onClick={() => setFilterStatus("")}
            className={`px-3 py-1 text-sm rounded border ${filterStatus === "" ? "bg-blue-100 text-blue-800 border-blue-600" : "border-gray-200 text-gray-600"}`}
          >
            All
          </button>
          {["PENDING", "CONFIRMED", "IN_PROGRESS", "COMPLETED", "CANCELLED"].map((s) => (
            <button
              key={s}
              onClick={() => setFilterStatus(s)}
              className={`px-3 py-1 text-sm rounded border ${filterStatus === s ? "bg-blue-100 text-blue-800 border-blue-600" : "border-gray-200 text-gray-600"}`}
            >
              {s}
            </button>
          ))}
        </div>
      </div>
      {bookings.length === 0 ? (
        <EmptyState message="No bookings found." />
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="border-b border-gray-200">
                <th className="pb-3 text-left text-sm font-medium text-gray-600">Booking ID</th>
                <th className="pb-3 text-left text-sm font-medium text-gray-600">Service</th>
                <th className="pb-3 text-left text-sm font-medium text-gray-600">Date</th>
                <th className="pb-3 text-left text-sm font-medium text-gray-600">Total</th>
                <th className="pb-3 text-left text-sm font-medium text-gray-600">Status</th>
                <th className="pb-3 text-left text-sm font-medium text-gray-600">Actions</th>
              </tr>
            </thead>
            <tbody>
              {bookings.map((b) => (
                <tr key={b.id} className="border-b border-gray-100 last:border-0">
                  <td className="py-4 text-gray-900">#{b.id.slice(0, 8)}</td>
                  <td className="py-4 text-gray-700">#{b.service_id.slice(0, 8)}</td>
                  <td className="py-4 text-gray-700 text-sm">
                    {new Date(b.booking_date).toLocaleString()}
                  </td>
                  <td className="py-4">${b.total_price}</td>
                  <td className="py-4">
                    <StatusBadge status={b.status as "PENDING" | "CONFIRMED" | "IN_PROGRESS" | "COMPLETED" | "CANCELLED"} />
                  </td>
                  <td className="py-4">
                    <select
                      className="border rounded-md px-2 py-1 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                      value={b.status}
                      onChange={(e) => handleStatusChange(b.id, e.target.value)}
                    >
                      {statusTransitions[b.status].map((s) => (
                        <option key={s} value={s}>
                          {s}
                        </option>
                      ))}
                    </select>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

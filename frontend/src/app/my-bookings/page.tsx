"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { StatusBadge } from "@/components/StatusBadge";
import { LoadingState, EmptyState, ErrorMessage } from "@/components/Feedback";
import type { Booking } from "@/types";

export default function MyBookingsPage() {
  const [bookings, setBookings] = useState<Booking[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function fetchBookings() {
      try {
        const res = await api.get("/bookings/");
        setBookings(res.data.items);
      } catch (err: unknown) {
        const message = err instanceof Error ? err.message : "Failed to load bookings";
        setError(message);
      } finally {
        setLoading(false);
      }
    }
    fetchBookings();
  }, []);

  const handleCancel = async (id: string) => {
    if (!window.confirm("Are you sure you want to cancel this booking?")) return;
    try {
      await api.put(`/bookings/${id}/cancel`);
      setBookings(bookings.map((b) => (b.id === id ? { ...b, status: "CANCELLED" } : b)));
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : "Failed to cancel booking";
      setError(message);
    }
  };

  if (loading) return <LoadingState />;
  if (error) return <ErrorMessage message={error} />;
  if (bookings.length === 0) return <EmptyState message="You have no bookings." />;

  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-900 mb-6">My Bookings</h1>
      <div className="space-y-4">
        {bookings.map((booking) => (
          <div key={booking.id} className="bg-white border border-gray-200 rounded-lg p-6 flex justify-between items-start">
            <div>
              <div className="flex justify-between items-start mb-2">
                <h3 className="font-semibold text-gray-900">Booking #{booking.id.slice(0, 8)}</h3>
                <StatusBadge status={booking.status as "PENDING" | "CONFIRMED" | "IN_PROGRESS" | "COMPLETED" | "CANCELLED"} />
              </div>
              <p className="text-gray-600 text-sm mb-2">
                <span className="font-medium">Date:</span>{" "}
                {new Date(booking.booking_date).toLocaleString()}
              </p>
              <p className="text-gray-600 text-sm mb-2">
                <span className="font-medium">Total:</span> ${booking.total_price}
              </p>
              {booking.details && (
                <p className="text-gray-600 text-sm mb-4">
                  <span className="font-medium">Details:</span> {booking.details}
                </p>
              )}
            </div>
            {booking.status === "PENDING" || booking.status === "CONFIRMED" ? (
              <button
                onClick={() => handleCancel(booking.id)}
                className="px-4 py-2 text-sm font-medium text-red-600 hover:bg-red-50 rounded"
              >
                Cancel
              </button>
            ) : null}
          </div>
        ))}
      </div>
    </div>
  );
}

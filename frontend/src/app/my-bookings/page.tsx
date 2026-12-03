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

  if (loading) return <LoadingState />;
  if (error) return <ErrorMessage message={error} />;
  if (bookings.length === 0) return <EmptyState message="You have no bookings." />;

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <div className="flex justify-between items-start md:flex-row md:items-center mb-8">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 mb-1">My Bookings</h1>
          <p className="text-sm text-gray-500">Manage and track all your bookings</p>
        </div>
        <div className="mt-4 md:mt-0">
          <span className="inline-flex items-center px-3 py-1 rounded-md text-xs font-medium bg-blue-50 text-blue-700">
            {bookings.filter((b) => b.status === "PENDING").length} Pending
          </span>
          <span className="ml-2 inline-flex items-center px-3 py-1 rounded-md text-xs font-medium bg-blue-50 text-blue-700">
            {bookings.filter((b) => b.status === "CONFIRMED").length} Confirmed
          </span>
          <span className="ml-2 inline-flex items-center px-3 py-1 rounded-md text-xs font-medium bg-green-50 text-green-700">
            {bookings.filter((b) => b.status === "COMPLETED").length} Completed
          </span>
        </div>
      </div>

      <div className="space-y-6">
        {bookings.map((booking) => (
          <div
            key={booking.id}
            className="bg-white border border-gray-200 rounded-xl p-6 shadow-sm hover:shadow-md transition-shadow duration-200"
          >
            <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4 mb-4">
              <div className="flex-1 flex flex-col sm:flex-row gap-3 sm:gap-4 items-center sm:items-start">
                <div className="flex-shrink-0">
                  <StatusBadge
                    status={booking.status as
                      | "PENDING"
                      | "CONFIRMED"
                      | "IN_PROGRESS"
                      | "COMPLETED"
                      | "CANCELLED"}
                  />
                </div>
                <div className="flex-1">
                  <h3 className="font-semibold text-gray-900">Booking #{booking.id.slice(0, 8)}</h3>
                  <p className="text-sm text-gray-500 mt-1">
                    <span className="font-medium">Service:</span> #{booking.service_id.slice(0, 8)}
                  </p>
                </div>
              </div>
              <div className="text-right md:text-left mt-4 sm:mt-0">
                <span className="text-lg font-bold text-gray-900">${booking.total_price}</span>
                <p className="text-xs text-gray-500 mt-1">
                  <span className="font-medium">Booking Date:</span>{" "}
                  {new Date(booking.booking_date).toLocaleDateString("en-US", {
                    weekday: "short",
                    year: "numeric",
                    month: "short",
                    day: "numeric",
                  })}
                </p>
              </div>
            </div>

            <div className="mt-4 pt-4 border-t border-gray-100">
              <div className="flex items-start gap-4">
                <div className="flex-1">
                  <p className="text-sm font-medium text-gray-700">Booking Date & Time</p>
                  <p className="text-sm text-gray-600">
                    {new Date(booking.booking_date).toLocaleString("en-US", {
                      weekday: "long",
                      year: "numeric",
                      month: "long",
                      day: "numeric",
                      hour: "numeric",
                      minute: "numeric",
                    })}
                  </p>
                </div>
                <div className="flex-1">
                  <p className="text-sm font-medium text-gray-700">Total Price</p>
                  <p className="text-sm text-gray-600">${booking.total_price}</p>
                </div>
              </div>

              {booking.details && (
                <div className="mt-4 pt-4 border-t border-gray-100">
                  <p className="text-sm font-medium text-gray-700">Booking Details</p>
                  <p className="text-sm text-gray-600 mt-1">{booking.details}</p>
                </div>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

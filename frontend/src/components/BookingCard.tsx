"use client";

import { StatusBadge } from "@/components/StatusBadge";
import type { Booking } from "@/types";

interface BookingCardProps {
  booking: Booking;
}

export function BookingCard({ booking }: BookingCardProps) {
  return (
    <div className="bg-white border border-gray-200 rounded-lg p-6">
      <div className="flex justify-between items-start mb-2">
        <h3 className="font-semibold text-gray-900">Booking #{booking.id.slice(0, 8)}</h3>
        <StatusBadge status={booking.status as "PENDING" | "CONFIRMED" | "IN_PROGRESS" | "COMPLETED" | "CANCELLED"} />
      </div>
      <p className="text-gray-600 text-sm mb-4">
        <span className="font-medium">Service:</span> {booking.service_id.slice(0, 8)}
      </p>
      <p className="text-gray-600 text-sm mb-4">
        <span className="font-medium">Date:</span>{" "}
        {new Date(booking.booking_date).toLocaleString()}
      </p>
      <p className="text-gray-600 text-sm mb-4">
        <span className="font-medium">Total:</span> ${booking.total_price}
      </p>
      {booking.details && (
        <p className="text-gray-600 text-sm mb-4">
          <span className="font-medium">Details:</span> {booking.details}
        </p>
      )}
    </div>
  );
}

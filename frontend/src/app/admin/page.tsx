"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { StatusBadge } from "@/components/StatusBadge";
import { LoadingState, EmptyState } from "@/components/Feedback";
import type { Service } from "@/types";
import type { Booking } from "@/types";

export default function AdminDashboardPage() {
  const [services, setServices] = useState<Service[]>([]);
  const [bookings, setBookings] = useState<Booking[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function fetchStats() {
      try {
        const [svcRes, bookingRes] = await Promise.all([
          api.get<{ items: Service[] }>("/services/", { params: { active_only: false } }),
          api.get<{ items: Booking[] }>("/admin/bookings/"),
        ]);
        setServices(svcRes.data.items);
        setBookings(bookingRes.data.items);
      } finally {
        setLoading(false);
      }
    }
    fetchStats();
  }, []);

  const activeServices = services.filter((s) => s.is_active).length;
  const pendingBookings = bookings.filter((b) => b.status === "PENDING").length;
  const completedBookings = bookings.filter((b) => b.status === "COMPLETED").length;

  if (loading) return <LoadingState />;

  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-900 mb-6">Admin Dashboard</h1>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <div className="bg-white border border-gray-200 rounded-lg p-6">
          <p className="text-gray-500 text-sm">Total Services</p>
          <p className="text-2xl font-bold">{services.length}</p>
        </div>
        <div className="bg-white border border-gray-200 rounded-lg p-6">
          <p className="text-gray-500 text-sm">Active Services</p>
          <p className="text-2xl font-bold text-green-600">{activeServices}</p>
        </div>
        <div className="bg-white border border-gray-200 rounded-lg p-6">
          <p className="text-gray-500 text-sm">Pending Bookings</p>
          <p className="text-2xl font-bold text-yellow-600">{pendingBookings}</p>
        </div>
        <div className="bg-white border border-gray-200 rounded-lg p-6">
          <p className="text-gray-500 text-sm">Completed Bookings</p>
          <p className="text-2xl font-bold text-green-600">{completedBookings}</p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <div className="bg-white border border-gray-200 rounded-lg p-6">
          <h3 className="font-semibold text-gray-900 mb-4">Recent Services</h3>
          {services.length === 0 ? (
            <EmptyState message="No services yet." />
          ) : (
            <div className="space-y-3">
              {services.slice(0, 5).map((s) => (
                <div key={s.id} className="flex justify-between items-center p-3 border-b last:border-0">
                  <span className="text-sm text-gray-700">{s.name}</span>
                  <span className="text-sm font-medium">${s.price}</span>
                </div>
              ))}
            </div>
          )}
        </div>
        <div className="bg-white border border-gray-200 rounded-lg p-6">
          <h3 className="font-semibold text-gray-900 mb-4">Recent Bookings</h3>
          {bookings.length === 0 ? (
            <EmptyState message="No bookings yet." />
          ) : (
            <div className="space-y-3">
              {bookings.slice(0, 5).map((b) => (
                <div key={b.id} className="flex justify-between items-center p-3 border-b last:border-0">
                  <div>
                    <span className="text-sm text-gray-700">Booking #{b.id.slice(0, 8)}</span>
                    <br />
                    <span className="text-xs text-gray-500">
                      {new Date(b.booking_date).toLocaleDateString()}
                    </span>
                  </div>
                  <StatusBadge status={b.status as "PENDING" | "CONFIRMED" | "IN_PROGRESS" | "COMPLETED" | "CANCELLED"} />
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

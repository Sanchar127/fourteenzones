"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useAuth } from "@/context/AuthContext";
import { api } from "@/lib/api";
import { LoadingState, EmptyState } from "@/components/Feedback";
import type { Service } from "@/types";
import type { Booking } from "@/types";

export default function DashboardPage() {
  const { user } = useAuth();
  const [services, setServices] = useState<Service[]>([]);
  const [bookings, setBookings] = useState<Booking[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function fetchData() {
      try {
        const [svcRes, bookingRes] = await Promise.all([
          api.get<{ items: Service[] }>("/services/", { params: { active_only: true } }),
          api.get<{ items: Booking[] }>("/bookings/"),
        ]);
        setServices(svcRes.data.items);
        setBookings(bookingRes.data.items);
      } finally {
        setLoading(false);
      }
    }
    fetchData();
  }, []);

  if (loading) return <LoadingState />;

  const isAdmin = user?.role === "ADMIN";

  if (isAdmin) {
    return (
      <div>
        <h1 className="text-2xl font-bold text-gray-900 mb-6">Admin Dashboard</h1>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
          <div className="bg-white border border-gray-200 rounded-lg p-6">
            <p className="text-gray-500 text-sm">Total Services</p>
            <p className="text-2xl font-bold">{services.length}</p>
          </div>
          <div className="bg-white border border-gray-200 rounded-lg p-6">
            <p className="text-gray-500 text-sm">Total Bookings</p>
            <p className="text-2xl font-bold">{bookings.length}</p>
          </div>
          <div className="bg-white border border-gray-200 rounded-lg p-6">
            <p className="text-gray-500 text-sm">Pending Bookings</p>
            <p className="text-2xl font-bold text-yellow-600">
              {bookings.filter((b) => b.status === "PENDING").length}
            </p>
          </div>
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          <div className="bg-white border border-gray-200 rounded-lg p-6">
            <h3 className="font-semibold text-gray-900 mb-4">Quick Actions</h3>
            <div className="space-y-2">
              <Link href="/admin/services" className="block px-4 py-3 border border-gray-200 rounded hover:bg-gray-50">
                Manage Services
              </Link>
              <Link href="/admin/bookings" className="block px-4 py-3 border border-gray-200 rounded hover:bg-gray-50">
                Manage Bookings
              </Link>
              <Link href="/admin/users" className="block px-4 py-3 border border-gray-200 rounded hover:bg-gray-50">
                Manage Users
              </Link>
            </div>
          </div>
        </div>
      </div>
    );
  }

  // Customer dashboard
  if (loading) return <LoadingState />;
  if (bookings.length === 0 && services.length === 0) {
    return (
      <div>
        <h1 className="text-2xl font-bold text-gray-900 mb-6">Customer Dashboard</h1>
        <EmptyState message="No bookings yet. Browse services to get started." />
        <div className="mt-6">
          <Link href="/services" className="px-4 py-2 text-sm font-medium text-white bg-blue-600 rounded hover:bg-blue-700">
            Browse Services
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-900 mb-6">Customer Dashboard</h1>
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        <div className="bg-white border border-gray-200 rounded-lg p-6">
          <p className="text-gray-500 text-sm">Available Services</p>
          <p className="text-2xl font-bold">{services.length}</p>
        </div>
        <div className="bg-white border border-gray-200 rounded-lg p-6">
          <p className="text-gray-500 text-sm">My Bookings</p>
          <p className="text-2xl font-bold">{bookings.length}</p>
        </div>
        <div className="bg-white border border-gray-200 rounded-lg p-6">
          <p className="text-gray-500 text-sm">Pending Bookings</p>
          <p className="text-2xl font-bold text-yellow-600">
            {bookings.filter((b) => b.status === "PENDING").length}
          </p>
        </div>
      </div>
      <div className="bg-white border border-gray-200 rounded-lg p-6">
        <h3 className="font-semibold text-gray-900 mb-4">Recent Bookings</h3>
        {bookings.length === 0 ? (
          <p className="text-gray-500">No bookings yet.</p>
        ) : (
          <div className="space-y-3">
            {bookings.slice(0, 5).map((b) => (
              <div key={b.id} className="flex justify-between items-center p-3 border-b last:border-0">
                <span className="text-sm text-gray-700">Booking #{b.id.slice(0, 8)}</span>
                <span className="text-sm font-medium">${b.total_price}</span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { api } from "@/lib/api";
import { StatusBadge } from "@/components/StatusBadge";
import { LoadingState, EmptyState } from "@/components/Feedback";
import type { Service } from "@/types";
import type { Booking } from "@/types";

interface SidebarItem {
  href: string;
  label: string;
  icon: string;
}

const ADMIN_SIDEBAR_ITEMS: SidebarItem[] = [
  { href: "/admin", label: "Dashboard", icon: "📊" },
  { href: "/admin/services", label: "Manage Services", icon: "🛠️" },
  { href: "/admin/bookings", label: "Manage Bookings", icon: "📅" },
  { href: "/admin/users", label: "Manage Users", icon: "👥" },
];

export default function AdminDashboardPage() {
  const [services, setServices] = useState<Service[]>([]);
  const [bookings, setBookings] = useState<Booking[]>([]);
  const [loading, setLoading] = useState(true);
  const [currentPath, setCurrentPath] = useState("/admin");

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

  useEffect(() => {
    setCurrentPath(typeof window !== "undefined" ? window.location.pathname : "/admin");
  }, []);

  const activeServices = services.filter((s) => s.is_active).length;
  const pendingBookings = bookings.filter((b) => b.status === "PENDING").length;
  const completedBookings = bookings.filter((b) => b.status === "COMPLETED").length;

  const isActive = (href: string) => currentPath === href || currentPath.startsWith(href + "/");

  if (loading) return <LoadingState />;

  return (
    <div className="flex flex-col lg:flex-row h-screen">
      {/* Admin Sidebar - Proper Navigation */}
      <aside className="hidden lg:flex flex-col w-72 bg-white border-r border-gray-200 shrink-0 z-10">
        <div className="flex items-center gap-2 p-6">
          <div className="w-8 h-8 bg-blue-600 rounded flex items-center justify-center text-white font-bold">
            SB
          </div>
          <span className="font-bold text-xl tracking-tight">ServiceBooking</span>
        </div>

        <nav className="flex-1 space-y-1 p-4">
          <h3 className="text-xs font-semibold text-gray-400 uppercase tracking-wider px-4 mb-6">
            Navigation
          </h3>
          {ADMIN_SIDEBAR_ITEMS.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              className={`flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-medium transition-all ${
                isActive(item.href)
                  ? "bg-blue-50 text-blue-600 border border-blue-200 shadow-sm"
                  : "text-gray-600 hover:bg-gray-50 hover:text-blue-600"
              }`}
            >
              <span className="w-6 text-center">{item.icon}</span>
              {item.label}
            </Link>
          ))}
        </nav>

        <div className="border-t border-gray-200 p-4 mt-auto">
          <p className="text-xs text-gray-400">Admin Panel</p>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 p-6 lg:p-8 overflow-y-auto">
        <div className="max-w-7xl mx-auto">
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
              <p className="text-gray-500 text-sm">Total Bookings</p>
              <p className="text-2xl font-bold text-blue-600">{bookings.length}</p>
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
      </main>
    </div>
  );
}

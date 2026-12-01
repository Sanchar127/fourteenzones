"use client";

import Link from "next/link";
import { useAuth } from "@/context/AuthContext";

export function Navbar() {
  const { user, isAuthenticated, logout, isLoading } = useAuth();

  if (isLoading) {
    return <div className="h-12 border-b" />;
  }

  return (
    <nav className="flex items-center justify-between px-6 py-3 bg-white border-b shadow-sm">
      <Link href="/" className="flex items-center gap-2">
        <div className="w-8 h-8 bg-blue-600 rounded flex items-center justify-center text-white font-bold">
          SB
        </div>
        <span className="font-bold text-xl tracking-tight">ServiceBooking</span>
      </Link>

      <div className="flex items-center gap-4">
        {!isAuthenticated ? (
          <>
            <Link href="/login" className="px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-100 rounded">
              Login
            </Link>
            <Link
              href="/register"
              className="px-4 py-2 text-sm font-medium text-white bg-blue-600 rounded hover:bg-blue-700"
            >
              Register
            </Link>
          </>
        ) : (
          <>
            {user?.role === "ADMIN" ? (
              <>
                <Link href="/admin/services" className="px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-100 rounded">
                  Services
                </Link>
                <Link href="/admin/bookings" className="px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-100 rounded">
                  Bookings
                </Link>
                <Link href="/admin/users" className="px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-100 rounded">
                  Users
                </Link>
              </>
            ) : (
              <>
                <Link href="/services" className="px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-100 rounded">
                  Services
                </Link>
                <Link href="/my-bookings" className="px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-100 rounded">
                  My Bookings
                </Link>
              </>
            )}
            <button
              onClick={logout}
              className="px-4 py-2 text-sm font-medium text-red-600 hover:bg-red-50 rounded"
            >
              Logout
            </button>
          </>
        )}
      </div>
    </nav>
  );
}

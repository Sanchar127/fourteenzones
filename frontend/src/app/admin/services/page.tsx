"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { api } from "@/lib/api";
import { LoadingState, EmptyState, ErrorMessage } from "@/components/Feedback";
import type { Service } from "@/types";

export default function AdminServicesPage() {
  const [services, setServices] = useState<Service[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function fetchServices() {
      try {
        const res = await api.get<{ items: Service[] }>("/services/", {
          params: { active_only: false },
        });
        setServices(res.data.items);
      } catch (err: unknown) {
        const message = err instanceof Error ? err.message : "Failed to load services";
        setError(message);
      } finally {
        setLoading(false);
      }
    }
    fetchServices();
  }, []);

  const handleDeactivate = async (id: string) => {
    if (!window.confirm("Deactivate this service?")) return;
    try {
      await api.delete(`/services/${id}`);
      setServices(services.map((s) => (s.id === id ? { ...s, is_active: false } : s)));
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : "Failed to deactivate service";
      setError(message);
    }
  };

  if (loading) return <LoadingState />;
  if (error) return <ErrorMessage message={error} />;

  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Service Management</h1>
        <a
          href="/admin/services/create"
          className="px-4 py-2 text-sm font-medium text-white bg-blue-600 rounded hover:bg-blue-700"
        >
          Create Service
        </a>
      </div>
      {services.length === 0 ? (
        <EmptyState message="No services found." />
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="border-b border-gray-200">
                <th className="pb-3 text-left text-sm font-medium text-gray-600">Name</th>
                <th className="pb-3 text-left text-sm font-medium text-gray-600">Price</th>
                <th className="pb-3 text-left text-sm font-medium text-gray-600">Status</th>
                <th className="pb-3 text-left text-sm font-medium text-gray-600">Actions</th>
              </tr>
            </thead>
            <tbody>
              {services.map((s) => (
                <tr key={s.id} className="border-b border-gray-100 last:border-0">
                  <td className="py-4 text-gray-900">{s.name}</td>
                  <td className="py-4">${s.price}</td>
                  <td className="py-4">
                    <span className={`px-2 py-1 rounded text-xs font-medium ${s.is_active ? "bg-green-100 text-green-800" : "bg-red-100 text-red-800"}`}>
                      {s.is_active ? "Active" : "Inactive"}
                    </span>
                  </td>
                  <td className="py-4">
                    <Link
                      href={`/admin/services/${s.id}/edit`}
                      className="text-sm text-blue-600 hover:text-blue-500 mr-3"
                    >
                      Edit
                    </Link>
                    <button
                      onClick={() => handleDeactivate(s.id)}
                      className="text-sm text-red-600 hover:text-red-500"
                    >
                      {s.is_active ? "Deactivate" : "Activate"}
                    </button>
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

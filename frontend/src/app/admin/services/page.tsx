"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { LoadingState, EmptyState, ErrorMessage } from "@/components/Feedback";
import { DataTable } from "@/components/DataTable";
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

  async function handleToggleActive(id: string, currentIsActive: boolean) {
    try {
      await api.delete(`/services/${id}`);
      setServices(services.map((s) => (s.id === id ? { ...s, is_active: !currentIsActive } : s)));
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : "Failed to update service";
      setError(message);
    }
  }

  const columns = [
    { key: "name", label: "Name" },
    { key: "price", label: "Price" },
    { key: "status", label: "Status" },
    { key: "actions", label: "Actions" },
  ];

  if (loading) return <LoadingState />;
  if (error) return <ErrorMessage message={error} />;

  return (
    <div className="max-w-7xl mx-auto">
      <div className="flex flex-col lg:flex-row justify-between items-start lg:items-center mb-6 gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Service Management</h1>
          <p className="text-gray-500">Create and manage available services</p>
        </div>
        <a
          href="/admin/services/create"
          className="px-4 py-2 text-sm font-medium text-white bg-blue-600 rounded hover:bg-blue-700 transition-colors flex items-center gap-2"
        >
          <span>+</span> Create Service
        </a>
      </div>

      {error && <ErrorMessage message={error} />}

      {services.length === 0 ? (
        <EmptyState message="No services found." />
      ) : (
        <div className="bg-white border border-gray-200 rounded-lg shadow-sm overflow-hidden">
          <DataTable
            columns={columns}
            data={services}
            renderCell={(item, key) => {
              switch (key) {
                case "name":
                  return <span className="text-gray-900 font-medium">{item.name}</span>;
                case "price":
                  return <span className="text-gray-900">${item.price}</span>;
                case "status":
                  return (
                    <span className={`px-2 py-1 rounded text-xs font-medium ${
                      item.is_active ? "bg-green-100 text-green-800" : "bg-red-100 text-red-800"
                    }`}
                    >
                      {item.is_active ? "Active" : "Inactive"}
                    </span>
                  );
                case "actions":
                  return (
                    <div className="flex items-center gap-2">
                      <a
                        href={`/admin/services/${item.id}/edit`}
                        className="px-3 py-1.5 text-xs font-medium text-blue-600 hover:bg-blue-50 rounded transition-colors"
                      >
                        Edit
                      </a>
                      <button
                        onClick={() => handleToggleActive(item.id, item.is_active)}
                        className="px-3 py-1.5 text-xs font-medium text-red-600 hover:bg-red-50 rounded transition-colors"
                      >
                        {item.is_active ? "Deactivate" : "Activate"}
                      </button>
                    </div>
                  );
                default:
                  return null;
              }
            }}
            emptyMessage="No services found."
          />
        </div>
      )}
    </div>
  );
}

"use client";

import { useState, useEffect } from "react";
import { api } from "@/lib/api";
import { ServiceCard } from "@/components/ServiceCard";
import { LoadingState, EmptyState, ErrorMessage } from "@/components/Feedback";
import type { Service } from "@/types";

export default function ServiceListingPage() {
  const [services, setServices] = useState<Service[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [search, setSearch] = useState("");

  useEffect(() => {
    async function fetchServices() {
      setLoading(true);
      try {
        const res = await api.get("/services/", {
          params: { active_only: true, search: search || undefined },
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
  }, [search]);

  if (loading) return <LoadingState />;
  if (error) return <ErrorMessage message={error} />;
  if (services.length === 0) return <EmptyState message="No services available." />;

  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Available Services</h1>
        <input
          type="text"
          placeholder="Search services..."
          className="border rounded-md px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
      </div>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {services.map((service) => (
          <ServiceCard key={service.id} service={service} />
        ))}
      </div>
    </div>
  );
}

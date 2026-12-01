"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { api } from "@/lib/api";
import { LoadingState, ErrorMessage } from "@/components/Feedback";
import type { Service } from "@/types";

export default function ServiceDetailsPage() {
  const params = useParams();
  const router = useRouter();
  const [service, setService] = useState<Service | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function fetchService() {
      try {
        const res = await api.get<Service>(`/services/${params.id}`);
        setService(res.data);
      } catch (err: unknown) {
        const message = err instanceof Error ? err.message : "Service not found";
        setError(message);
      } finally {
        setLoading(false);
      }
    }
    fetchService();
  }, [params.id]);

  if (loading) return <LoadingState />;
  if (error || !service) return <ErrorMessage message={error || "Service not found"} />;

  return (
    <div className="max-w-2xl">
      <div className="flex justify-between items-start mb-6">
        <h1 className="text-2xl font-bold text-gray-900">{service.name}</h1>
        <span className="text-xs font-medium px-2 py-1 rounded-full bg-gray-100 text-gray-600">
          ${service.price}
        </span>
      </div>
      {service.description && (
        <p className="text-gray-600 mb-6">{service.description}</p>
      )}
      <div className="bg-white border border-gray-200 rounded-lg p-6">
        <p className="text-gray-600 mb-2"><span className="font-medium">Status:</span> {service.is_active ? "Active" : "Inactive"}</p>
        <p className="text-gray-600 mb-2"><span className="font-medium">Price:</span> ${service.price}</p>
        <p className="text-gray-600 mb-2"><span className="font-medium">ID:</span> {service.id}</p>
      </div>
      {service.is_active && (
        <div className="mt-6">
          <button
            onClick={() => router.push(`/services/${service.id}/book`)}
            className="w-full py-3 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700"
          >
            Book This Service
          </button>
        </div>
      )}
    </div>
  );
}

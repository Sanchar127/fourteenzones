"use client";

import { useState, useEffect } from "react";
import { useParams, useRouter } from "next/navigation";
import { api } from "@/lib/api";
import { ErrorMessage } from "@/components/Feedback";
import type { Service } from "@/types";

export default function BookingCreationPage() {
  const params = useParams();
  const router = useRouter();
  const [service, setService] = useState<Service | null>(null);
  const [bookingDate, setBookingDate] = useState("");
  const [details, setDetails] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    async function fetchService() {
      try {
        const res = await api.get<Service>(`/services/${params.id}`);
        setService(res.data);
      } catch (err: unknown) {
        const message = err instanceof Error ? err.message : "Service not found";
        setError(message);
      }
    }
    fetchService();
  }, [params.id]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await api.post("/bookings/", {
        service_id: service!.id,
        booking_date: bookingDate,
        details: details || undefined,
      });
      router.push("/my-bookings");
    } catch (err: unknown) {
      const message = err instanceof Error ? err.message : "Failed to create booking";
      setError(message);
    } finally {
      setLoading(false);
    }
  };

  if (error) return <ErrorMessage message={error} />;
  if (!service) return null;

  return (
    <div className="max-w-md">
      <h1 className="text-2xl font-bold text-gray-900 mb-6">Create Booking</h1>
      <div className="bg-white border border-gray-200 rounded-lg p-6">
        <p className="text-gray-600 mb-4">
          <span className="font-medium">Service:</span> {service.name}
        </p>
        <p className="text-gray-600 mb-4">
          <span className="font-medium">Price:</span> ${service.price}
        </p>
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700">Booking Date & Time</label>
            <input
              type="datetime-local"
              required
              className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
              value={bookingDate}
              onChange={(e) => setBookingDate(e.target.value)}
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700">Details / Requirements (optional)</label>
            <textarea
              rows={3}
              className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500"
              value={details}
              onChange={(e) => setDetails(e.target.value)}
            />
          </div>
          <button
            type="submit"
            disabled={loading}
            className="w-full py-3 px-4 border border-transparent rounded-md shadow-sm text-sm font-medium text-white bg-blue-600 hover:bg-blue-700 disabled:opacity-50"
          >
            {loading ? "Creating booking..." : "Create Booking"}
          </button>
        </form>
      </div>
    </div>
  );
}

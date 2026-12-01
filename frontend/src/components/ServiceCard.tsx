"use client";

import Link from "next/link";
import type { Service } from "@/types";

interface ServiceCardProps {
  service: Service;
}

export function ServiceCard({ service }: ServiceCardProps) {
  return (
    <div className="bg-white border border-gray-200 rounded-lg p-6 hover:shadow-md transition-shadow">
      <div className="flex justify-between items-start mb-4">
        <h3 className="font-semibold text-gray-900">{service.name}</h3>
        <span className="text-xs font-medium px-2 py-1 rounded-full bg-gray-100 text-gray-600">
          ${service.price}
        </span>
      </div>
      {service.description && (
        <p className="text-gray-600 text-sm mb-4 line-clamp-2">{service.description}</p>
      )}
      <div className="flex items-center justify-between">
        <Link
          href={`/services/${service.id}`}
          className="px-4 py-2 text-sm font-medium text-white bg-blue-600 rounded hover:bg-blue-700"
        >
          View Details
        </Link>
        <span className="text-sm font-medium text-gray-900">
          {service.is_active ? "Active" : "Inactive"}
        </span>
      </div>
    </div>
  );
}

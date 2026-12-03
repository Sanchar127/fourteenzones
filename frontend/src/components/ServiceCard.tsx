"use client";

import Link from "next/link";
import { StatusBadge } from "@/components/StatusBadge";
import type { Service } from "@/types";

interface ServiceCardProps {
  service: Service;
}

export function ServiceCard({ service }: ServiceCardProps) {
  return (
    <div className="bg-white border border-gray-200 rounded-xl p-6 shadow-sm hover:shadow-md transition-all duration-300 group">
      <div className="flex flex-col gap-4">
        <div className="flex justify-between items-start">
          <h3 className="font-semibold text-gray-900 text-lg">{service.name}</h3>
          <span className="text-xs font-medium px-2.5 py-1 rounded-full bg-blue-50 text-blue-700">
            ${service.price}
          </span>
        </div>
        {service.description && (
          <p className="text-gray-600 text-sm mb-4 line-clamp-2">{service.description}</p>
        )}
        <div className="flex justify-between items-center pt-4 border-t border-gray-100">
          <Link
            href={`/services/${service.id}`}
            className="flex items-center gap-2 px-3 py-2 text-sm font-medium text-white bg-blue-600 rounded-lg hover:bg-blue-700 transition-colors"
          >
            View Details
          </Link>
          <span className={`px-2 py-1 rounded text-xs font-medium ${
            service.is_active ? "bg-green-50 text-green-700" : "bg-red-50 text-red-700"
          }`}>
            {service.is_active ? "Active" : "Inactive"}
          </span>
        </div>
      </div>
    </div>
  );
}

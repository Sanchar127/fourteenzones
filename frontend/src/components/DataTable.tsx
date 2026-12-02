"use client";

import React from "react";

interface DataTableProps<T> {
  columns: { key: string; label: string }[];
  data: T[];
  renderCell: (item: T, column: string) => React.ReactNode;
  emptyMessage?: string;
  rowClassName?: string;
  cellClassName?: string;
}

export function DataTable<T>({
  columns,
  data,
  renderCell,
  emptyMessage = "No data found.",
  rowClassName = "",
  cellClassName = "",
}: DataTableProps<T>) {
  if (!data || data.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center py-12 text-center">
        <p className="text-gray-500">{emptyMessage}</p>
      </div>
    );
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-left border-collapse">
        <thead>
          <tr className="border-b border-gray-200">
            {columns.map((col) => (
              <th
                key={col.key}
                className={`pb-3 text-left text-sm font-medium text-gray-600 ${cellClassName}`}
              >
                {col.label}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {data.map((item, index) => (
            <tr key={index} className={`border-b border-gray-100 last:border-0 ${rowClassName}`}>
              {columns.map((col) => (
                <td key={col.key} className={`py-4 ${cellClassName}`}>
                  {renderCell(item, col.key)}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

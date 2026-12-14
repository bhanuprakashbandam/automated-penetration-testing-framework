"use client";

import { useEffect, useState } from "react";
import { getModules } from "@/lib/api";

type Module = {
  module_id: string;
  name: string;
  description: string;
  version: string;
  available: boolean;
  capabilities: string[];
};

export default function ModulesPage() {
  const [modules, setModules] = useState<Module[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function loadModules() {
      try {
        const data = await getModules();
        setModules(data.modules);
      } catch (err) {
        setError("Unable to connect to SurakshaNetra API");
      } finally {
        setLoading(false);
      }
    }

    loadModules();
  }, []);

  if (loading) {
    return <div className="p-6">Loading modules...</div>;
  }

  if (error) {
    return (
      <div className="p-6 text-red-500">
        {error}
      </div>
    );
  }

  return (
    <div className="p-6">
      <h1 className="text-2xl font-bold">
        Security Modules
      </h1>

      <p className="mt-2 text-gray-500">
        {modules.length} modules available
      </p>

      <div className="mt-6 grid gap-4 md:grid-cols-2 lg:grid-cols-3">
        {modules.map((module) => (
          <div
            key={module.module_id}
            className="rounded-xl border p-5 shadow-sm"
          >
            <h2 className="text-lg font-semibold">
              {module.name}
            </h2>

            <p className="mt-2 text-sm text-gray-500">
              {module.description}
            </p>

            <div className="mt-4 text-sm">
              <p>
                <strong>Version:</strong>{" "}
                {module.version}
              </p>

              <p>
                <strong>Status:</strong>{" "}
                {module.available
                  ? "Available"
                  : "Unavailable"}
              </p>
            </div>

            <div className="mt-4 flex flex-wrap gap-2">
              {module.capabilities.map((capability) => (
                <span
                  key={capability}
                  className="rounded-full border px-2 py-1 text-xs"
                >
                  {capability}
                </span>
              ))}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
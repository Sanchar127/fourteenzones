"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { useRouter } from "next/navigation";

export function SetupGuard({ children }: { children: React.ReactNode }) {
  const [checking, setChecking] = useState(true);
  const router = useRouter();

  useEffect(() => {
    let mounted = true;
    async function checkSetup() {
      try {
        // Skip if user already has a token
        const token = typeof document !== "undefined" ? document.cookie.match("token=([^;]+)") : null;
        if (token) {
          setChecking(false);
          return;
        }
        const res = await api.get("/auth/setup-status");
        if (res.data.setup_needed && mounted) {
          router.push("/setup");
        }
      } catch {
        // If endpoint fails, assume setup is not needed
      } finally {
        if (mounted) setChecking(false);
      }
    }
    checkSetup();
    return () => { mounted = false; };
  }, [router]);

  if (checking) {
    return null;
  }
  return <>{children}</>;
}

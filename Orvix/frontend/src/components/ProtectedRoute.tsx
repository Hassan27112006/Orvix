"use client";

import { useEffect, useState } from "react";
import { useRouter, usePathname } from "next/navigation";
import { useAuthStore } from "@/store/authStore";
import { Loader2 } from "lucide-react";

interface ProtectedRouteProps {
  children: React.ReactNode;
  allowedRoles?: string[];
}

export default function ProtectedRoute({ children, allowedRoles }: ProtectedRouteProps) {
  const router = useRouter();
  const pathname = usePathname();
  const { user, isAuthenticated, isLoading, checkAuth } = useAuthStore();
  const [hasVerified, setHasVerified] = useState(false);

  useEffect(() => {
    async function verify() {
      if (!isAuthenticated) {
        await checkAuth();
      }
      setHasVerified(true);
    }
    verify();
  }, [isAuthenticated, checkAuth]);

  useEffect(() => {
    if (isLoading || !hasVerified) return;

    if (!user) {
      // Redirect to login if user isn't authenticated
      router.replace(`/login?redirect=${pathname}`);
    } else if (allowedRoles && !allowedRoles.includes(user.role)) {
      // Role enforcement
      if (user.role === "ADMIN") router.replace("/admin");
      else if (user.role === "RECRUITER") router.replace("/employer");
      else router.replace("/dashboard");
    }
  }, [user, isLoading, hasVerified, router, pathname, allowedRoles]);

  // View state before the check completes
  if (isLoading || !hasVerified) {
    return (
      <div className="flex h-screen w-full items-center justify-center">
        <Loader2 className="w-10 h-10 animate-spin text-blue-500" />
      </div>
    );
  }

  // Prevent flash of content for unauthenticated viewers
  if (!user || (allowedRoles && !allowedRoles.includes(user.role))) {
    return null;
  }

  return <>{children}</>;
}


"use client";

import { useRouter } from "next/navigation";
import { useAuth } from "@/context/AuthContext";

export default function DashboardPage() {
  const { user, logoutUser } = useAuth();
  const router = useRouter();

  async function handleLogout() {
    try {
      await logoutUser();
      router.replace("/login");
    } catch (error) {
      console.error("Logout failed:", error);
    }
  }

  return (
    <main className="min-h-screen bg-slate-50">
      <nav className="flex items-center justify-between border-b bg-white px-8 py-5">
        <h1 className="text-xl font-bold text-blue-700">
          PlacementPilot AI
        </h1>

        <button
          onClick={handleLogout}
          className="rounded-lg bg-red-600 px-5 py-2 text-white hover:bg-red-700"
        >
          Logout
        </button>
      </nav>

      <section className="mx-auto max-w-5xl px-6 py-12">
        <h2 className="text-3xl font-bold text-slate-900">
          Welcome back!
        </h2>

        <p className="mt-3 text-slate-600">
          You're signed in as {user?.email}
        </p>

        <div className="mt-8 rounded-xl border bg-white p-6 shadow-sm">
          <p className="text-sm text-slate-500">Your account ID</p>
          <p className="mt-1 text-xl font-semibold text-slate-900">
            {user?.id}
          </p>
        </div>
      </section>
    </main>
  );
}

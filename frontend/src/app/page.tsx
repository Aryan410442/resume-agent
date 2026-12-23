export const instant = false;
import GoogleSignIn from "@/components/GoogleSignIn";
type DatabaseStatus = {
  database: string;
  status: string;
};

async function getDatabaseStatus(): Promise<DatabaseStatus | null> {
  try {
    const response = await fetch(
      `${process.env.BACKEND_URL}/health/db`,
      { cache: "no-store" }
    );

    if (!response.ok) {
      return null;
    }

    return await response.json();
  } catch {
    return null;
  }
}

export default async function Home() {
  const db = await getDatabaseStatus();

  return (
    <main className="min-h-screen bg-slate-950 text-white flex items-center justify-center p-8">
      <div className="max-w-xl w-full space-y-6">
        <h1 className="text-4xl font-bold">
          PlacementPilot AI
        </h1>

        <p className="text-slate-400">
          AI-powered placement preparation platform
        </p>

        <div className="rounded-xl border border-slate-700 p-6 space-y-4">
          <h2 className="text-xl font-semibold">
            System Health
          </h2>

          <div className="flex justify-between">
            <span>Frontend</span>
            <span className="text-green-400">
              Running
            </span>
          </div>

          <div className="flex justify-between">
            <span>Backend</span>
            <span className="text-green-400">
              {db ? "Connected" : "Unavailable"}
            </span>
          </div>

          <div className="flex justify-between">
            <span>PostgreSQL</span>
            <span className={db ? "text-green-400" : "text-red-400"}>
              {db?.database ?? "Disconnected"}
            </span>
          </div>
        </div>
        <div className="rounded-xl border border-slate-700 p-6">
          <GoogleSignIn />
        </div>

      </div>
    </main>
  );
}

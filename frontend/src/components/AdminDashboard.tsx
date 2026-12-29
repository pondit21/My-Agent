import { Shield } from "lucide-react";
import { useEffect, useState } from "react";
import { api, type UserProfile } from "../services/api";

interface AdminDashboardProps {
  user: UserProfile | null;
}

export function AdminDashboard({ user }: AdminDashboardProps) {
  const [stats, setStats] = useState<Record<string, number> | null>(null);
  const [users, setUsers] = useState<UserProfile[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!user || user.role !== "admin") return;
    Promise.all([api.getAdminStats(), api.listUsers()])
      .then(([s, u]) => {
        setStats(s);
        setUsers(u);
      })
      .catch((err) => setError(err instanceof Error ? err.message : "Failed to load admin data."));
  }, [user]);

  if (!user || user.role !== "admin") {
    return (
      <div className="rounded-2xl border border-slate-200 bg-white p-6 text-sm dark:border-slate-700 dark:bg-slate-800">
        Admin privileges are required to view this dashboard.
      </div>
    );
  }

  async function handleToggle(id: number) {
    const updated = await api.toggleUserActive(id);
    setUsers((prev) => prev.map((u) => (u.id === id ? updated : u)));
  }

  return (
    <div className="space-y-6">
      <h2 className="flex items-center gap-2 text-lg font-semibold">
        <Shield className="h-5 w-5 text-blue-600" aria-hidden="true" />
        Admin Dashboard
      </h2>

      {error && <p className="text-sm text-red-600">{error}</p>}

      {stats && (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
          {Object.entries(stats).map(([key, val]) => (
            <div
              key={key}
              className="rounded-xl border border-slate-200 bg-white p-4 dark:border-slate-700 dark:bg-slate-800"
            >
              <p className="text-xs uppercase text-slate-500">{key.replaceAll("_", " ")}</p>
              <p className="mt-1 text-2xl font-bold">{val}</p>
            </div>
          ))}
        </div>
      )}

      <div className="overflow-x-auto rounded-2xl border border-slate-200 bg-white dark:border-slate-700 dark:bg-slate-800">
        <table className="w-full text-left text-sm">
          <caption className="p-4 text-left font-semibold">Registered Users</caption>
          <thead className="border-b border-slate-200 bg-slate-50 dark:border-slate-700 dark:bg-slate-900">
            <tr>
              <th scope="col" className="px-4 py-3">Name</th>
              <th scope="col" className="px-4 py-3">Email</th>
              <th scope="col" className="px-4 py-3">Role</th>
              <th scope="col" className="px-4 py-3">Status</th>
              <th scope="col" className="px-4 py-3">Action</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-200 dark:divide-slate-700">
            {users.map((u) => (
              <tr key={u.id}>
                <td className="px-4 py-3 font-medium">{u.full_name}</td>
                <td className="px-4 py-3">{u.email}</td>
                <td className="px-4 py-3">{u.role}</td>
                <td className="px-4 py-3">{u.is_active ? "Active" : "Disabled"}</td>
                <td className="px-4 py-3">
                  <button
                    type="button"
                    onClick={() => void handleToggle(u.id)}
                    className="rounded-lg border border-slate-300 px-3 py-1 text-xs hover:bg-slate-100 dark:border-slate-600 dark:hover:bg-slate-700"
                  >
                    {u.is_active ? "Disable" : "Enable"}
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

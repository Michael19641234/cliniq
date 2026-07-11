import { useEffect, useState } from "react";

import { patientsApi } from "../api/endpoints";

/** "Who is this for?" picker -- lists the logged-in patient's self record
 * plus any dependents, defaulting to the primary (self) record. */
export default function FamilyMemberSelect({ value, onChange }) {
  const [members, setMembers] = useState([]);

  useEffect(() => {
    patientsApi.mine().then((res) => {
      const list = res.data.results ?? res.data;
      setMembers(list);
      if (!value && list.length > 0) {
        const primary = list.find((m) => m.is_primary) || list[0];
        onChange(primary.id);
      }
    });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <div>
      <label className="block text-sm font-medium text-slate-700 mb-1">Who is this for?</label>
      <select
        value={value || ""}
        onChange={(e) => onChange(Number(e.target.value))}
        className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
      >
        {members.map((m) => (
          <option key={m.id} value={m.id}>
            {m.is_primary ? `${m.full_name} (you)` : m.full_name}
          </option>
        ))}
      </select>
    </div>
  );
}

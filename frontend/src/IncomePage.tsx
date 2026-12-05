import { useEffect, useState, type FormEvent } from "react";
import { createIncome, deleteIncome, updateIncome, listIncome, type Income } from "./services/income";

export default function IncomePage() {
  const [entries, setEntries] = useState<Income[] | null>(null);
  const [failed, setFailed] = useState(false);

  const [saving, setSaving] = useState(false);
  const [saveError, setSaveError] = useState("");

  const [editing, setEditing] = useState<Income | null>(null);
  async function removeIncome(row: Income) {
    if (!window.confirm(`Delete ${row.source}?`)) return;
    setSaving(true);
    setSaveError("");
    try {
      await deleteIncome(row.id);
      setEntries(rows => rows?.filter(item => item.id !== row.id) ?? []);
      if (editing?.id === row.id) setEditing(null);
    } catch {
      setSaveError("Could not delete this income. Try again.");
    } finally {
      setSaving(false);
    }
  }

  async function saveIncome(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const data = new FormData(form);
    setSaving(true);
    setSaveError("");
    try {
      const input = {
        source: String(data.get("source")).trim(),
        currency: String(data.get("currency")),
        notes: String(data.get("notes")).trim() || null,
        amount: String(data.get("amount")),
        received_on: String(data.get("date")),
      };
      const saved = editing ? await updateIncome(editing.id, input) : await createIncome(input);
      setEntries(rows => [saved, ...(rows ?? []).filter(row => row.id !== saved.id)].sort(
        (a, b) => b.received_on.localeCompare(a.received_on) || b.id - a.id
      ));
      form.reset();
      setEditing(null);
    } catch {
      setSaveError("Could not save this income. Check the details and try again.");
    } finally {
      setSaving(false);
    }
  }

  useEffect(() => {
    let active = true;
    listIncome().then(
      (rows) => { if (active) setEntries(rows); },
      () => { if (active) setFailed(true); },
    );
    return () => { active = false; };
  }, []);

  if (failed) return <p role="alert">Could not load entries.</p>;
  if (entries === null) return <p role="status">Loading entries…</p>;
  return <section className="panel transactions">
    <h2>Income</h2>
    <form key={editing?.id ?? "new"} onSubmit={saveIncome}>
      <fieldset disabled={saving}>
        <legend>{editing ? "Edit income" : "Add income"}</legend>
        <p><label>Source <input name="source" defaultValue={editing?.source} required maxLength={100} pattern=".*\S.*" /></label></p>
        <p><label>Currency <input name="currency" defaultValue={editing?.currency ?? "ZAR"} required maxLength={3} pattern="[A-Z]{3}" /></label></p>
        <p><label>Amount <input name="amount" defaultValue={editing?.amount} type="number" min="0.01" max="9999999999.99" step="0.01" required /></label></p>
        <p><label>Received on <input name="date" defaultValue={editing?.received_on} type="date" required /></label></p>
        <p><label>Notes <input name="notes" defaultValue={editing?.notes ?? ""} maxLength={500} /></label></p>
        <button type="submit">{saving ? "Saving…" : "Save income"}</button>
        {editing && <button type="button" onClick={() => setEditing(null)}>Cancel edit</button>}
      </fieldset>
      {saveError && <p role="alert">{saveError}</p>}
    </form>
    {entries.length === 0 ? <p>No income yet.</p> :
      <ul>{entries.map(row => <li key={row.id}>
        {row.source} · {row.currency} {row.amount} · {row.received_on} {row.notes}
        <button disabled={saving} onClick={() => { setSaveError(""); setEditing(row); }}>Edit</button>
        <button disabled={saving} onClick={() => removeIncome(row)}>Delete</button>
      </li>)}</ul>}
  </section>;
}
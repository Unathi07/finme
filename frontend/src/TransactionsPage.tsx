import { useEffect, useState, type FormEvent } from "react";
import { createExpense, deleteExpense, updateExpense, listTransactions, type Transaction } from "./services/transactions";

export default function TransactionsPage() {
  const [transactions, setTransactions] = useState<Transaction[] | null>(null);
  const [failed, setFailed] = useState(false);

  const [saving, setSaving] = useState(false);
  const [saveError, setSaveError] = useState("");

  const [editing, setEditing] = useState<Transaction | null>(null);
  const editDate = editing ? new Date(editing.occurred_at) : null;
  const localDate = editDate ? new Date(editDate.getTime() - editDate.getTimezoneOffset() * 60000).toISOString().slice(0,16) : "";

  async function removeExpense(row: Transaction) {
    if (!window.confirm(`Delete ${row.description}?`)) return;
    setSaving(true);
    setSaveError("");
    try {
      await deleteExpense(row.id);
      setTransactions(rows => rows?.filter(item => item.id !== row.id) ?? []);
      if (editing?.id === row.id) setEditing(null);
    } catch {
      setSaveError("Could not delete this expense. Try again.");
    } finally {
      setSaving(false);
    }
  }

  async function saveExpense(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const data = new FormData(form);
    setSaving(true);
    setSaveError("");
    try {
      const input = {
        description: String(data.get("description")).trim(),
        category: String(data.get("category")).trim(),
        amount: String(data.get("amount")),
        occurred_at: editing && data.get("date") === localDate ? editing.occurred_at : new Date(String(data.get("date"))).toISOString(),
      };
      const saved = editing ? await updateExpense(editing.id, input) : await createExpense(input);
      setTransactions(rows => [saved, ...(rows ?? []).filter(row => row.id !== saved.id)].sort(
        (a, b) => Date.parse(b.occurred_at) - Date.parse(a.occurred_at) || b.id - a.id
      ));
      form.reset();
      setEditing(null);
    } catch {
      setSaveError("Could not save this expense. Check the details and try again.");
    } finally {
      setSaving(false);
    }
  }

  useEffect(() => {
    let active = true;
    listTransactions().then(
      (rows) => { if (active) setTransactions(rows); },
      () => { if (active) setFailed(true); },
    );
    return () => { active = false; };
  }, []);

  if (failed) return <p role="alert">Could not load transactions.</p>;
  if (transactions === null) return <p role="status">Loading transactions…</p>;
  return <section className="panel transactions">
    <h2>Transactions</h2>
    <form key={editing?.id ?? "new"} onSubmit={saveExpense}>
      <fieldset disabled={saving}>
        <legend>{editing ? "Edit expense" : "Add expense"}</legend>
        <p><label>Description <input name="description" defaultValue={editing?.description} required maxLength={200} pattern=".*\S.*" /></label></p>
        <p><label>Category <input name="category" defaultValue={editing?.category} required maxLength={50} pattern=".*\S.*" /></label></p>
        <p><label>Amount (ZAR) <input name="amount" defaultValue={editing?.amount} type="number" min="0.01" max="999999999999.99" step="0.01" required /></label></p>
        <p><label>Date and time <input name="date" defaultValue={localDate} type="datetime-local" required /></label></p>
        <button type="submit">{saving ? "Saving…" : "Save expense"}</button>
        {editing && <button type="button" onClick={() => setEditing(null)}>Cancel edit</button>}
      </fieldset>
      {saveError && <p role="alert">{saveError}</p>}
    </form>
    {transactions.length === 0 ? <p>No transactions yet.</p> :
      <ul>{transactions.map(row => <li key={row.id}>
        {row.description} · {row.category} · R{row.amount} · {new Date(row.occurred_at).toLocaleDateString("en-ZA")}
        <button disabled={saving} onClick={() => { setSaveError(""); setEditing(row); }}>Edit</button>
        <button disabled={saving} onClick={() => removeExpense(row)}>Delete</button>
      </li>)}</ul>}
  </section>;
}
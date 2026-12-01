import { apiGet, apiPost, apiPatch, apiDelete } from "./api";

export type Transaction = {
    id: number;
    amount: string;
    description: string;
    currency: "ZAR";
    occurred_at: string;
    category: string;
    kind: "expense";
};

export function listTransactions() {
    return apiGet<Transaction[]>("/transactions");
}
export function createExpense(input: Pick<Transaction, "description" | "category" | "amount" | "occurred_at">) {
  return apiPost<Transaction>("/transactions", input);
}
export function updateExpense(id: number, input: Partial<Omit<Transaction, "id">>) {
  return apiPatch<Transaction>(`/transactions/${id}`, input);
}
export function deleteExpense(id: number) {
  return apiDelete(`/transactions/${id}`);
}

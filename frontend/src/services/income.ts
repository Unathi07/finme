import { apiDelete, apiGet, apiPatch, apiPost } from "./api";

type IncomeInput = {
  source: string;
  amount: string;
  currency: string;
  received_on: string;
  notes: string | null;
};

export type Income = IncomeInput & { id: number };

export function listIncome() {
  return apiGet<Income[]>("/income");
}

export function createIncome(input: IncomeInput) {
  return apiPost<Income>("/income", input);
}

export function updateIncome(id: number, input: IncomeInput) {
  return apiPatch<Income>(`/income/${id}`, input);
}

export function deleteIncome(id: number) {
  return apiDelete(`/income/${id}`);
}

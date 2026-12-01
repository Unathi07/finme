import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import TransactionsPage from "./TransactionsPage";

afterEach(() => { cleanup(); vi.unstubAllGlobals(); });
const row = {id: 42, amount: "25.00", category: "Travel", description: "Bus fare", occurred_at: "2026-12-01T08:00:00Z", currency: "ZAR", kind: "expense"};

it("creates, edits and deletes a saved expense through the API", async () => {
  const fetch = vi.fn()
    .mockResolvedValueOnce(Response.json([]))
    .mockResolvedValueOnce(Response.json(row))
    .mockResolvedValueOnce(Response.json({...row, description: "Train fare"}))
    .mockResolvedValueOnce(new Response(null, {status: 204}));
  vi.stubGlobal("fetch", fetch);
  vi.stubGlobal("confirm", () => true);
  render(<TransactionsPage />);
  await screen.findByText("No transactions yet.");
  for (const [label, value] of [["Description","Bus fare"],["Category","Travel"],["Amount (ZAR)","25.00"],["Date and time","2026-12-01T10:00"]]) {
    fireEvent.change(screen.getByLabelText(label), {target:{value}});
  }
  fireEvent.click(screen.getByText("Save expense"));
  const item = await screen.findByRole("listitem");
  expect(item).toHaveTextContent("Bus fare");
  fireEvent.click(within(item).getByText("Edit"));
  fireEvent.change(screen.getByLabelText("Description"), {target:{value:"Train fare"}});
  fireEvent.click(screen.getByText("Save expense"));
  await screen.findByText(/Train fare/);
  fireEvent.click(screen.getByText("Delete"));
  await screen.findByText("No transactions yet.");
  expect(fetch.mock.calls.map(call => call[1].method)).toEqual(["GET","POST","PATCH","DELETE"]);
  expect(fetch.mock.calls[2][0]).toMatch(/transactions\/42$/);
});

it("shows an error when the list cannot load", async () => {
  vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response(null,{status:503})));
  render(<TransactionsPage />);
  expect(await screen.findByRole("alert")).toHaveTextContent("Could not load");
});

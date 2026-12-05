import { cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, expect, it, vi } from "vitest";
import IncomePage from "./IncomePage";

afterEach(() => { cleanup(); vi.unstubAllGlobals(); });
const row = {id: 42, amount: "25.00", currency: "ZAR", source: "Tutoring", received_on: "2026-12-01", notes: null};

it("creates, edits and deletes a saved income through the API", async () => {
  const fetch = vi.fn()
    .mockResolvedValueOnce(Response.json([]))
    .mockResolvedValueOnce(Response.json(row))
    .mockResolvedValueOnce(Response.json({...row, source: "Weekend tutoring"}))
    .mockResolvedValueOnce(new Response(null, {status: 204}));
  vi.stubGlobal("fetch", fetch);
  vi.stubGlobal("confirm", () => true);
  render(<IncomePage />);
  await screen.findByText("No income yet.");
  for (const [label, value] of [["Source","Tutoring"],["Amount","25.00"],["Received on","2026-12-01"]]) {
    fireEvent.change(screen.getByLabelText(label), {target:{value}});
  }
  fireEvent.click(screen.getByText("Save income"));
  const item = await screen.findByRole("listitem");
  expect(item).toHaveTextContent("Tutoring");
  fireEvent.click(within(item).getByText("Edit"));
  fireEvent.change(screen.getByLabelText("Source"), {target:{value:"Weekend tutoring"}});
  fireEvent.click(screen.getByText("Save income"));
  await screen.findByText(/Weekend tutoring/);
  fireEvent.click(screen.getByText("Delete"));
  await screen.findByText("No income yet.");
  expect(fetch.mock.calls.map(call => call[1].method)).toEqual(["GET","POST","PATCH","DELETE"]);
  expect(fetch.mock.calls[2][0]).toMatch(/income\/42$/);
});

it("shows an error when the list cannot load", async () => {
  vi.stubGlobal("fetch", vi.fn().mockResolvedValue(new Response(null,{status:503})));
  render(<IncomePage />);
  expect(await screen.findByRole("alert")).toHaveTextContent("Could not load");
});

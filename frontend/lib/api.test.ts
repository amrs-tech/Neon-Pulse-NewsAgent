import { describe, expect, it, vi } from "vitest";
import { api } from "./api";

describe("api client", () => {
  it("does not expect raw secrets from settings", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async () => ({
        ok: true,
        json: async () => ({
          gemini_key_configured: true,
          linkedin_session_configured: false,
          gemini_model: "gemini-1.5-flash"
        })
      }))
    );

    const settings = await api.getSettings();

    expect(settings.gemini_key_configured).toBe(true);
    expect("api_key" in settings).toBe(false);
  });

  it("sends exactly one selected news item to the draft endpoint", async () => {
    const fetchMock = vi.fn(async () => ({
      ok: true,
      json: async () => ({ draft_text: "Draft?", word_count: 1 })
    }));
    vi.stubGlobal("fetch", fetchMock);

    await api.generateDraft({
      id: "1",
      title: "Story",
      summary: "Summary",
      source_url: "https://example.com",
      timestamp: new Date().toISOString(),
      source: "Hacker News"
    });

    const [, init] = fetchMock.mock.calls[0];
    expect(JSON.parse(init.body as string)).toEqual({
      news_item: expect.objectContaining({ id: "1", title: "Story" })
    });
  });
});

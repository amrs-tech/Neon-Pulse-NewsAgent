export type NewsItem = {
  id: string;
  title: string;
  summary: string;
  source_url: string;
  timestamp: string;
  source: string;
};

export type SettingsStatus = {
  gemini_key_configured: boolean;
  linkedin_session_configured: boolean;
  linkedin_browsers_configured: BrowserType[];
  gemini_model: string;
};

export type BrowserType = "chromium" | "firefox";

export type DraftResponse = {
  draft_text: string;
  word_count: number;
};

export type CourierResult = {
  status: "ready_for_manual_posting" | "posted_detected";
  message: string;
  post_url?: string | null;
};

const API_BASE = process.env.NEXT_PUBLIC_BACKEND_URL ?? "http://localhost:8000";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers ?? {})
    }
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data.detail ?? `Request failed with ${response.status}`);
  }
  return data as T;
}

export const api = {
  getSettings: () => request<SettingsStatus>("/api/settings"),
  saveGeminiKey: (apiKey: string, model: string) =>
    request<SettingsStatus>("/api/settings/gemini-key", {
      method: "POST",
      body: JSON.stringify({ api_key: apiKey, model })
    }),
  setupLinkedInSession: (browserType: BrowserType) =>
    request<CourierResult>("/api/linkedin/session/setup", {
      method: "POST",
      body: JSON.stringify({ browser_type: browserType })
    }),
  scoutNews: () =>
    request<NewsItem[]>("/api/news/scout", {
      method: "POST",
      body: JSON.stringify({})
    }),
  generateDraft: (newsItem: NewsItem) =>
    request<DraftResponse>("/api/drafts/generate", {
      method: "POST",
      body: JSON.stringify({ news_item: newsItem })
    }),
  preparePost: (approvedText: string, browserType: BrowserType) =>
    request<CourierResult>("/api/linkedin/prepare-post", {
      method: "POST",
      body: JSON.stringify({ approved_text: approvedText, browser_type: browserType })
    })
};

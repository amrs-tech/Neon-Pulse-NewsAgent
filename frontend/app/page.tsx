"use client";

import { AnimatePresence, motion } from "framer-motion";
import {
  Check,
  ExternalLink,
  Flame,
  KeyRound,
  Loader2,
  RadioTower,
  Send,
  Settings,
  Sparkles,
  Wand2
} from "lucide-react";
import { FormEvent, memo, useEffect, useMemo, useState } from "react";
import { api, BrowserType, CourierResult, NewsItem, SettingsStatus } from "@/lib/api";
import clsx from "clsx";

type AgentStep = "Scout" | "Curator" | "Ghostwriter" | "Courier";
type Toast = { tone: "cyan" | "magenta"; message: string };

const steps: AgentStep[] = ["Scout", "Curator", "Ghostwriter", "Courier"];
const smoothSpring = { type: "spring", stiffness: 210, damping: 28, mass: 0.78 } as const;
const softTween = { duration: 0.36, ease: [0.22, 1, 0.36, 1] } as const;

export default function Home() {
  const [settings, setSettings] = useState<SettingsStatus | null>(null);
  const [apiKey, setApiKey] = useState("");
  const [model, setModel] = useState("gemini-1.5-flash");
  const [news, setNews] = useState<NewsItem[]>([]);
  const [selected, setSelected] = useState<NewsItem | null>(null);
  const [draft, setDraft] = useState("");
  const [activeStep, setActiveStep] = useState<AgentStep>("Scout");
  const [busy, setBusy] = useState<string | null>(null);
  const [toast, setToast] = useState<Toast | null>(null);
  const [highIntensity, setHighIntensity] = useState(true);
  const [linkedInBrowser, setLinkedInBrowser] = useState<BrowserType>("chromium");

  useEffect(() => {
    api
      .getSettings()
      .then((status) => {
        setSettings(status);
        setModel(status.gemini_model);
        if (status.linkedin_browsers_configured.includes("firefox")) {
          setLinkedInBrowser("firefox");
        }
      })
      .catch((error) => showToast(error.message, "cyan"));
  }, []);

  const selectedIndex = useMemo(
    () => (selected ? news.findIndex((item) => item.id === selected.id) : -1),
    [news, selected]
  );

  function showToast(message: string, tone: Toast["tone"] = "cyan") {
    setToast({ message, tone });
    window.setTimeout(() => setToast(null), 4200);
  }

  async function saveSettings(event: FormEvent) {
    event.preventDefault();
    setBusy("settings");
    try {
      const status = await api.saveGeminiKey(apiKey, model);
      setSettings(status);
      setApiKey("");
      showToast("Gemini key saved locally.", "magenta");
    } catch (error) {
      showToast(error instanceof Error ? error.message : "Could not save settings.");
    } finally {
      setBusy(null);
    }
  }

  async function setupLinkedIn() {
    setBusy("linkedin");
    try {
      const result = await api.setupLinkedInSession(linkedInBrowser);
      const status = await api.getSettings();
      setSettings(status);
      showToast(result.message, "magenta");
    } catch (error) {
      showToast(error instanceof Error ? error.message : "LinkedIn setup failed.");
    } finally {
      setBusy(null);
    }
  }

  async function runScout() {
    setBusy("scout");
    setActiveStep("Scout");
    setSelected(null);
    setDraft("");
    try {
      const items = await api.scoutNews();
      setNews(items);
      setActiveStep("Curator");
      showToast(`Scout found ${items.length} signals.`);
    } catch (error) {
      showToast(error instanceof Error ? error.message : "Scout failed.");
    } finally {
      setBusy(null);
    }
  }

  function chooseStory(item: NewsItem) {
    setSelected(item);
    setActiveStep("Curator");
  }

  async function generateDraft() {
    if (!selected) return;
    setBusy("draft");
    setActiveStep("Ghostwriter");
    try {
      const response = await api.generateDraft(selected);
      setDraft(response.draft_text);
      showToast(`Draft ready at ${response.word_count} words.`, "magenta");
    } catch (error) {
      showToast(error instanceof Error ? error.message : "Ghostwriter failed.");
    } finally {
      setBusy(null);
    }
  }

  async function preparePost() {
    setBusy("courier");
    setActiveStep("Courier");
    try {
      const result: CourierResult = await api.preparePost(draft, linkedInBrowser);
      showToast(result.message, "magenta");
      if (result.post_url) {
        window.open(result.post_url, "_blank", "noopener,noreferrer");
      }
    } catch (error) {
      showToast(error instanceof Error ? error.message : "Courier failed.");
    } finally {
      setBusy(null);
    }
  }

  return (
    <main className={clsx("crt-overlay min-h-screen overflow-hidden px-4 py-5 sm:px-6 lg:px-8", highIntensity && "neon-intense")}>
      <div className="mx-auto grid max-w-7xl gap-5 lg:grid-cols-[320px_1fr]">
        <aside className="rounded-lg border border-cyanPulse/35 bg-slate-950/70 p-5 shadow-cyan backdrop-blur-md">
          <div className="mb-6 flex items-center justify-between">
            <div>
              <p className="text-xs uppercase tracking-[0.28em] text-cyanPulse/80">Neon-Pulse</p>
              <h1 className="mt-2 text-2xl font-semibold text-white">Agent Console</h1>
            </div>
            <Settings className="h-6 w-6 text-magentaPulse" aria-hidden="true" />
          </div>

          <form className="space-y-4" onSubmit={saveSettings}>
            <label className="block text-sm text-slate-200">
              Gemini API key
              <input
                value={apiKey}
                onChange={(event) => setApiKey(event.target.value)}
                placeholder={settings?.gemini_key_configured ? "Configured" : "Paste key"}
                type="password"
                className="mt-2 w-full rounded-md border border-cyanPulse/25 bg-slate-950/80 px-3 py-2 text-sm text-white outline-none transition-colors duration-300 focus:border-cyanPulse focus:shadow-cyan"
              />
            </label>
            <label className="block text-sm text-slate-200">
              Gemini model
              <input
                value={model}
                onChange={(event) => setModel(event.target.value)}
                className="mt-2 w-full rounded-md border border-cyanPulse/25 bg-slate-950/80 px-3 py-2 text-sm text-white outline-none transition-colors duration-300 focus:border-cyanPulse focus:shadow-cyan"
              />
            </label>
            <button
              type="submit"
              disabled={!apiKey || busy === "settings"}
              className="flex w-full items-center justify-center gap-2 rounded-md border border-magentaPulse/70 bg-magentaPulse/10 px-4 py-2 text-sm font-semibold text-white shadow-magenta transition-colors duration-300 hover:bg-magentaPulse/20 disabled:cursor-not-allowed disabled:opacity-45"
            >
              {busy === "settings" ? <Loader2 className="h-4 w-4 animate-spin" /> : <KeyRound className="h-4 w-4" />}
              Save Key
            </button>
          </form>

          <div className="mt-6 space-y-3 border-t border-white/10 pt-5">
            <StatusLine label="Gemini" active={Boolean(settings?.gemini_key_configured)} />
            <StatusLine
              label={`LinkedIn ${linkedInBrowser}`}
              active={Boolean(settings?.linkedin_browsers_configured?.includes(linkedInBrowser))}
            />
            <div className="grid grid-cols-2 gap-2 rounded-md border border-white/10 bg-white/5 p-1">
              <BrowserButton
                browser="chromium"
                active={linkedInBrowser === "chromium"}
                configured={Boolean(settings?.linkedin_browsers_configured?.includes("chromium"))}
                onClick={setLinkedInBrowser}
              />
              <BrowserButton
                browser="firefox"
                active={linkedInBrowser === "firefox"}
                configured={Boolean(settings?.linkedin_browsers_configured?.includes("firefox"))}
                onClick={setLinkedInBrowser}
              />
            </div>
            <button
              onClick={setupLinkedIn}
              disabled={busy === "linkedin"}
              className="flex w-full items-center justify-center gap-2 rounded-md border border-cyanPulse/50 bg-cyanPulse/10 px-4 py-2 text-sm font-semibold text-cyanPulse transition-colors duration-300 hover:bg-cyanPulse/20 disabled:cursor-not-allowed disabled:opacity-45"
            >
              {busy === "linkedin" ? <Loader2 className="h-4 w-4 animate-spin" /> : <ExternalLink className="h-4 w-4" />}
              Setup {linkedInBrowser}
            </button>
            <label className="flex items-center justify-between rounded-md border border-white/10 bg-white/5 px-3 py-3 text-sm text-slate-200">
              High intensity
              <input
                type="checkbox"
                checked={highIntensity}
                onChange={(event) => setHighIntensity(event.target.checked)}
                className="h-4 w-4 accent-cyanPulse"
              />
            </label>
          </div>
        </aside>

        <section className="min-w-0 rounded-lg border border-white/10 bg-slate-950/55 p-5 backdrop-blur-md">
          <Stepper activeStep={activeStep} busy={busy} />

          <div className="mt-6 flex flex-wrap items-center justify-between gap-3">
            <div>
              <p className="text-xs uppercase tracking-[0.3em] text-cyanPulse/80">Multi-agent stage</p>
              <h2 className="mt-2 text-3xl font-semibold text-white">Scout, select, write, hand off</h2>
            </div>
            <button
              onClick={runScout}
              disabled={busy === "scout"}
              className="flex items-center gap-2 rounded-md border border-cyanPulse/70 bg-cyanPulse/10 px-4 py-2 text-sm font-semibold text-cyanPulse shadow-cyan transition-colors duration-300 hover:bg-cyanPulse/20 disabled:cursor-not-allowed disabled:opacity-45"
            >
              {busy === "scout" ? <Loader2 className="h-4 w-4 animate-spin" /> : <RadioTower className="h-4 w-4" />}
              Run Scout
            </button>
          </div>

          <AnimatePresence mode="wait">
            <motion.div
              key={news.length ? "signals" : "empty"}
              initial={{ opacity: 0, y: 14 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -10 }}
              transition={softTween}
              className="mt-6"
            >
              <NewsGrid items={news} selectedId={selected?.id} onSelect={chooseStory} />
            </motion.div>
          </AnimatePresence>

          <div className="mt-6 grid gap-5 xl:grid-cols-[minmax(0,1fr)_360px]">
            <section className="rounded-lg border border-cyanPulse/25 bg-black/30 p-4">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <div>
                  <p className="text-xs uppercase tracking-[0.25em] text-magentaPulse/80">Ghostwriter</p>
                  <h3 className="mt-1 text-xl font-semibold text-white">Draft Area</h3>
                </div>
                <button
                  onClick={generateDraft}
                  disabled={!selected || busy === "draft"}
                  className="flex items-center gap-2 rounded-md border border-magentaPulse/60 bg-magentaPulse/10 px-4 py-2 text-sm font-semibold text-white transition-colors duration-300 hover:bg-magentaPulse/20 disabled:cursor-not-allowed disabled:opacity-45"
                >
                  {busy === "draft" ? <Loader2 className="h-4 w-4 animate-spin" /> : <Wand2 className="h-4 w-4" />}
                  Generate
                </button>
              </div>
              <textarea
                value={draft}
                onChange={(event) => setDraft(event.target.value)}
                placeholder="Generated LinkedIn draft appears here."
                className="mt-4 min-h-64 w-full resize-y rounded-md border border-white/10 bg-slate-950/80 p-4 text-sm leading-6 text-slate-100 outline-none transition-colors duration-300 focus:border-cyanPulse focus:shadow-cyan"
              />
              <div className="mt-3 flex flex-wrap items-center justify-between gap-3 text-sm text-slate-400">
                <span>{draft.trim() ? `${draft.trim().split(/\s+/).length} words` : "No draft yet"}</span>
                <button
                  onClick={preparePost}
                  disabled={!draft.trim() || busy === "courier"}
                  className="flex items-center gap-2 rounded-md border border-magentaPulse bg-magentaPulse/15 px-4 py-2 font-semibold text-white shadow-magenta transition-colors duration-300 hover:bg-magentaPulse/25 disabled:cursor-not-allowed disabled:opacity-45"
                >
                  {busy === "courier" ? <Loader2 className="h-4 w-4 animate-spin" /> : <Send className="h-4 w-4" />}
                  Approve
                </button>
              </div>
            </section>

            <section className="rounded-lg border border-white/10 bg-black/25 p-4">
              <p className="text-xs uppercase tracking-[0.25em] text-cyanPulse/80">Selection</p>
              {selected ? (
                <div className="mt-4 space-y-3 text-sm text-slate-300">
                  <p className="text-lg font-semibold text-white">{selected.title}</p>
                  <p>{selected.summary}</p>
                  <a className="inline-flex items-center gap-2 text-cyanPulse hover:text-white" href={selected.source_url} target="_blank" rel="noreferrer">
                    Source <ExternalLink className="h-4 w-4" />
                  </a>
                  <p className="text-slate-500">Signal #{selectedIndex + 1}</p>
                </div>
              ) : (
                <p className="mt-4 text-sm text-slate-400">Run Scout and select one signal.</p>
              )}
            </section>
          </div>
        </section>
      </div>

      <AnimatePresence>
        {toast && (
          <motion.div
            initial={{ opacity: 0, y: 18, scale: 0.98 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={{ opacity: 0, y: 18, scale: 0.98 }}
            transition={softTween}
            className={clsx(
              "fixed bottom-5 right-5 z-[60] max-w-sm rounded-lg border bg-slate-950/90 px-4 py-3 text-sm text-white backdrop-blur-xl",
              toast.tone === "magenta" ? "border-magentaPulse shadow-magenta" : "border-cyanPulse shadow-cyan"
            )}
          >
            {toast.message}
          </motion.div>
        )}
      </AnimatePresence>
    </main>
  );
}

function StatusLine({ label, active }: { label: string; active: boolean }) {
  return (
    <div className="flex items-center justify-between text-sm">
      <span className="text-slate-300">{label}</span>
      <span className={clsx("flex items-center gap-2", active ? "text-greenSignal" : "text-slate-500")}>
        <span className={clsx("h-2 w-2 rounded-full", active ? "bg-greenSignal shadow-[0_0_10px_#52ff9f]" : "bg-slate-600")} />
        {active ? "Ready" : "Missing"}
      </span>
    </div>
  );
}

function BrowserButton({
  browser,
  active,
  configured,
  onClick
}: {
  browser: BrowserType;
  active: boolean;
  configured: boolean;
  onClick: (browser: BrowserType) => void;
}) {
  return (
    <button
      type="button"
      onClick={() => onClick(browser)}
      className={clsx(
        "flex min-h-10 items-center justify-center gap-2 rounded px-2 text-xs font-semibold capitalize transition-colors duration-300",
        active ? "bg-cyanPulse/15 text-cyanPulse shadow-cyan" : "text-slate-400 hover:bg-white/5 hover:text-white"
      )}
    >
      {browser === "firefox" ? <Flame className="h-4 w-4" /> : <ExternalLink className="h-4 w-4" />}
      {browser}
      <span className={clsx("h-1.5 w-1.5 rounded-full", configured ? "bg-greenSignal" : "bg-slate-600")} />
    </button>
  );
}

const Stepper = memo(function Stepper({ activeStep, busy }: { activeStep: AgentStep; busy: string | null }) {
  const activeIndex = steps.indexOf(activeStep);
  return (
    <div className="grid gap-3 sm:grid-cols-4">
      {steps.map((step, index) => {
        const active = index === activeIndex;
        const done = index < activeIndex;
        return (
          <motion.div
            layout
            key={step}
            transition={smoothSpring}
            className={clsx(
              "transform-gpu rounded-md border px-3 py-3 transition-colors duration-300 will-change-transform",
              active ? "border-cyanPulse bg-cyanPulse/10 pulsing-agent" : "border-white/10 bg-white/[0.03]",
              done && "border-greenSignal/60"
            )}
          >
            <div className="flex items-center justify-between gap-2">
              <span className="text-xs uppercase tracking-[0.22em] text-slate-400">0{index + 1}</span>
              {done ? <Check className="h-4 w-4 text-greenSignal" /> : active && busy ? <Loader2 className="h-4 w-4 animate-spin text-cyanPulse" /> : <Sparkles className="h-4 w-4 text-cyanPulse/70" />}
            </div>
            <p className="mt-2 font-semibold text-white">{step}</p>
          </motion.div>
        );
      })}
    </div>
  );
});

const NewsGrid = memo(function NewsGrid({
  items,
  selectedId,
  onSelect
}: {
  items: NewsItem[];
  selectedId?: string;
  onSelect: (item: NewsItem) => void;
}) {
  if (!items.length) {
    return (
      <div className="rounded-lg border border-dashed border-cyanPulse/30 bg-black/25 p-8 text-center text-slate-400">
        Awaiting Scout signal.
      </div>
    );
  }

  return (
    <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
      {items.map((item) => {
        const selected = selectedId === item.id;
        return (
          <motion.article
            layout
            key={item.id}
            whileHover={{ scale: 1.012, y: -3 }}
            whileTap={{ scale: 0.995 }}
            transition={smoothSpring}
            className={clsx(
              "transform-gpu rounded-lg border bg-slate-950/70 p-4 transition-colors duration-300 will-change-transform",
              selected ? "neon-border-magenta neon-selected" : "border-cyanPulse/25 hover:border-cyanPulse hover:shadow-cyan"
            )}
          >
            <p className="text-xs uppercase tracking-[0.22em] text-cyanPulse/75">{item.source}</p>
            <h3 className="mt-3 min-h-16 text-lg font-semibold leading-6 text-white">{item.title}</h3>
            <p className="mt-3 line-clamp-4 text-sm leading-6 text-slate-300">{item.summary}</p>
            <div className="mt-4 flex items-center justify-between gap-3">
              <time className="text-xs text-slate-500">{new Date(item.timestamp).toLocaleString()}</time>
              <button
                onClick={() => onSelect(item)}
                className={clsx(
                  "rounded-md border px-3 py-2 text-sm font-semibold transition-colors duration-300",
                  selected
                    ? "border-magentaPulse bg-magentaPulse/20 text-white shadow-magenta"
                    : "border-cyanPulse/50 bg-cyanPulse/10 text-cyanPulse hover:bg-cyanPulse/20"
                )}
              >
                {selected ? "Selected" : "Select"}
              </button>
            </div>
          </motion.article>
        );
      })}
    </div>
  );
});

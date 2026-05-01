import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./lib/**/*.{js,ts,jsx,tsx,mdx}"
  ],
  theme: {
    extend: {
      colors: {
        void: "#020617",
        cyanPulse: "#00f2ff",
        magentaPulse: "#ff00e5",
        amberSignal: "#f8d84a",
        greenSignal: "#52ff9f"
      },
      boxShadow: {
        cyan: "0 0 10px rgba(0, 242, 255, .75), 0 0 24px rgba(0, 242, 255, .32)",
        magenta: "0 0 12px rgba(255, 0, 229, .75), 0 0 28px rgba(255, 0, 229, .28)"
      },
      fontFamily: {
        display: ["var(--font-geist-sans)", "Inter", "system-ui", "sans-serif"]
      }
    }
  },
  plugins: []
};

export default config;

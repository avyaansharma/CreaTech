import type { Config } from "tailwindcss";

export default {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        background: "var(--background)",
        foreground: "var(--foreground)",
        createch: {
          blue: "#0056b3",
          lightBlue: "#e6f2ff",
          darkBlue: "#003d82",
          accent: "#00d4ff"
        }
      },
    },
  },
  plugins: [],
} satisfies Config;

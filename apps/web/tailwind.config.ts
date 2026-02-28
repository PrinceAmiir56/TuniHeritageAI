import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./src/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: {
    extend: {
      colors: {
        heritage: {
          50: "#fdf8f0",
          100: "#f9edd9",
          200: "#f2d7af",
          300: "#e9bb7e",
          400: "#df994e",
          500: "#d67d2e",
          600: "#c76524",
          700: "#a54d20",
          800: "#853e21",
          900: "#6c341e",
        },
        sea: {
          50: "#f0f9ff",
          100: "#e0f2fe",
          500: "#0ea5e9",
          600: "#0284c7",
          700: "#0369a1",
        },
      },
    },
  },
  plugins: [require("tailwindcss-animate")],
};

export default config;

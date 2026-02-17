/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        risk: {
          low: '#10b981',
          medium: '#f59e0b',
          high: '#ef4444',
        },
        fintech: {
          deep: '#0a0e14',
          surface: '#121820',
          accent: '#3b82f6',
          muted: '#94a3b8',
        }
      }
    },
  },
  plugins: [],
}

/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        paper: {
          50: '#fdfdfb',
          100: '#faf8f2',
          200: '#f4f1e6',
          300: '#eae5d4',
          400: '#dcd4be',
          border: '#e6dfce',
        },
        marigold: {
          50: '#fffbeb',
          100: '#fef3c7',
          200: '#fde68a',
          300: '#fcd34d',
          400: '#fbbf24',
          500: '#f59e0b',
          600: '#d97706',
          700: '#b45309',
          800: '#92400e',
          900: '#78350f',
        },
        ink: {
          light: '#334155',
          DEFAULT: '#1e293b',
          dark: '#0f172a',
          blue: '#1e3a8a',
        },
        chalk: '#ffffff',
      },
      fontFamily: {
        handwriting: ['"Caveat"', '"Patrick Hand"', '"Architects Daughter"', 'cursive'],
        sans: ['"Inter"', 'system-ui', '-apple-system', 'sans-serif'],
        mono: ['"Fira Code"', 'monospace'],
      },
      boxShadow: {
        'notebook': '0 4px 20px -2px rgba(44, 34, 18, 0.08), 0 2px 6px -1px rgba(44, 34, 18, 0.04)',
        'sheet': '0 10px 30px -5px rgba(0, 0, 0, 0.08), 0 4px 12px -2px rgba(0, 0, 0, 0.04)',
        'sticky': '2px 4px 10px rgba(0,0,0,0.1)',
      }
    },
  },
  plugins: [],
}

/** @type {import('tailwindcss').Config} */
module.exports = {
  darkMode: 'class',
  content: [
    './app/**/*.{js,ts,jsx,tsx,mdx}',
    './pages/**/*.{js,ts,jsx,tsx,mdx}',
    './components/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      colors: {
        background: '#06090e',
        surface: {
          1: '#0b111b',
          2: '#111a2a',
          3: '#182337',
          elevated: '#1f2c44',
        },
      },
    },
  },
  plugins: [],
};

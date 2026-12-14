/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        bg: {
          primary: '#0A0F14',
          workspace: '#0E151D',
          panel: '#131C25',
          elevated: '#17212B',
        },
        text: {
          primary: '#F3F7FA',
          secondary: '#98A7B5',
          muted: '#647381',
        },
        accent: {
          DEFAULT: '#54E6C1',
          hover: '#42c9a6',
          muted: 'rgba(84, 230, 193, 0.15)',
        },
        status: {
          success: '#54E6C1',
          warning: '#F4B942',
          error: '#FF5E5B',
          info: '#70A7FF',
          muted: '#647381',
        },
        border: {
          subtle: 'rgba(255, 255, 255, 0.08)',
          strong: 'rgba(255, 255, 255, 0.16)',
        }
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'BlinkMacSystemFont', '"Segoe UI"', 'sans-serif'],
      },
    },
  },
  plugins: [],
}

/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        brand: {
          DEFAULT: '#6C10BC',
          hover: '#560C96',
          deep: '#3B0764',
          tint: '#F6F0FC',
          lavender: '#EDE2FA',
        },
        darkBg: '#0F071A',
        ground: '#FFFFFF',
        offWhite: '#FAFAFC',
        ink: '#14141A',
        charcoal: '#595053',
        slateMuted: '#71717A',
        verified: '#10B981',
        estimated: '#D97706',
        alertRed: '#EF4444',
      },
      fontFamily: {
        display: ["'Plus Jakarta Sans'", "'Inter'", 'sans-serif'],
        sans: ["'Inter'", 'system-ui', 'sans-serif'],
      },
      boxShadow: {
        vedam: '0 10px 30px -12px rgba(108, 16, 188, 0.14)',
        vedamLg: '0 20px 45px -16px rgba(108, 16, 188, 0.22)',
      },
    },
  },
  plugins: [],
};

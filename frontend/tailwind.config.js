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
        // SentinelAI Premium Black/Dark SOC Command Center Palette
        canvas: '#0A0D14',
        surface: '#111625',
        surfaceHover: '#161D31',
        sidebar: '#0D111D',
        sidebarHover: '#161D31',
        sidebarBorder: '#1F263D',
        border: '#1F263D',
        
        // High-Contrast Dark Theme Typography
        heading: '#FFFFFF',
        body: '#E2E8F0',
        muted: '#94A3B8',
        subtle: '#64748B',

        // Vibrant Cybersecurity Neon Accents
        primary: {
          DEFAULT: '#7367F0',
          hover: '#8275FA',
          light: 'rgba(115, 103, 240, 0.15)',
          subtle: 'rgba(115, 103, 240, 0.08)',
        },
        cyan: {
          DEFAULT: '#00B8D9',
          light: 'rgba(0, 184, 217, 0.15)',
          subtle: 'rgba(0, 184, 217, 0.08)',
        },
        success: {
          DEFAULT: '#28C76F',
          light: 'rgba(40, 199, 111, 0.15)',
          subtle: 'rgba(40, 199, 111, 0.08)',
        },
        warning: {
          DEFAULT: '#FF9F43',
          light: 'rgba(255, 159, 67, 0.15)',
          subtle: 'rgba(255, 159, 67, 0.08)',
        },
        critical: {
          DEFAULT: '#EA5455',
          light: 'rgba(234, 84, 85, 0.15)',
          subtle: 'rgba(234, 84, 85, 0.08)',
        },
        danger: {
          DEFAULT: '#EA5455',
          light: 'rgba(234, 84, 85, 0.15)',
          subtle: 'rgba(234, 84, 85, 0.08)',
        },

        // Materio Tokens for backward compatibility
        'materio-bg': '#0A0D14',
        'materio-bgDark': '#0A0D14',
        'materio-surface': '#111625',
        'materio-surfaceDark': '#111625',
        'materio-sidebar': '#0D111D',
        'materio-border': '#1F263D',
        'materio-borderDark': '#1F263D',
        'materio-text': '#FFFFFF',
        'materio-textDark': '#FFFFFF',
        'materio-muted': '#94A3B8',
        'materio-primary': '#7367F0',
      },
      fontFamily: {
        sans: ['Inter', '-apple-system', 'BlinkMacSystemFont', 'Segoe UI', 'Roboto', 'sans-serif'],
        mono: ['JetBrains Mono', 'Fira Code', 'Consolas', 'monospace']
      },
      boxShadow: {
        'card': '0 2px 8px 0 rgba(47, 43, 61, 0.06)',
        'card-hover': '0 6px 18px 0 rgba(47, 43, 61, 0.10)',
        'dropdown': '0 8px 24px 0 rgba(47, 43, 61, 0.14)',
        'primary-glow': '0 2px 8px 0 rgba(115, 103, 240, 0.35)',
      },
      borderRadius: {
        'card': '12px',
        'pill': '9999px',
      },
      keyframes: {
        fadeInUp: {
          '0%': { opacity: '0', transform: 'translateY(8px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
        fadeIn: {
          '0%': { opacity: '0' },
          '100%': { opacity: '1' },
        },
        pulseGlow: {
          '0%, 100%': { opacity: '1', transform: 'scale(1)' },
          '50%': { opacity: '0.6', transform: 'scale(1.15)' },
        }
      },
      animation: {
        'fade-in-up': 'fadeInUp 0.3s cubic-bezier(0.16, 1, 0.3, 1) forwards',
        'fade-in': 'fadeIn 0.2s ease-out forwards',
        'pulse-glow': 'pulseGlow 2s cubic-bezier(0.4, 0, 0.6, 1) infinite',
      }
    },
  },
  plugins: [],
}

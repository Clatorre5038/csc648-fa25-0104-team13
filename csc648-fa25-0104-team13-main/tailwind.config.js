/** @type {import('tailwindcss').Config} */
const colors = require('tailwindcss/colors')

module.exports = {
  content: [
    './application/core/templates/**/*.html',
    './application/**/*.js',
  ],
  safelist: [
    'text-yellow-400', 'text-gray-300',
    'absolute', 'pointer-events-auto',
    'top-4', 'right-4', 'bottom-4', 'left-4',
  // Combined positioning
    'top-4 left-4', 
    'top-4 right-4',
    'bottom-4 left-4',
    'bottom-4 right-4'
  ],
  theme: {
    extend: {
      colors: {
        sfsupurple: {
          light: '#6B46C1', // Added light variant
          DEFAULT: '#463077',
          dark: '#231161'
        },
        sfsuYellow: {
          DEFAULT: '#C99700', // Fixed space before hex code
          dark: '#E9D597'
        },
        // Preserve default colors
        ...colors,
      }
    },
  },
  plugins: [],
}
/** @type {import('tailwindcss').Config} */
export default {
    content: [
        "./index.html",
        "./src/**/*.{js,ts,jsx,tsx}",
    ],
    theme: {
        extend: {
            colors: {
                primary: '#000000', // Black for primary actions (Fashion standard)
                secondary: '#4A4A4A', // Dark Gray for secondary text
                accent: '#D4AF37', // Gold/Metallic accent (optional, for premium feel)
                background: '#FFFFFF', // White background
                surface: '#FAFAFA', // Very light gray surface
                error: '#FF3B30', // Keep red for errors
            },
            fontFamily: {
                sans: ['Inter', 'system-ui', 'sans-serif'],
            }
        },
    },
    plugins: [],
}

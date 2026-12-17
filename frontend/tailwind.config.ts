import type { Config } from 'tailwindcss'

export default <Partial<Config>>{
  corePlugins: {
    // Custom .container in assets/css/tailwind.css avoids invalid @media (min-width: 90%)
    container: false,
  },
}

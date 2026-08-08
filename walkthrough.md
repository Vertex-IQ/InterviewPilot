# Frontend Foundation Walkthrough

The foundational frontend for **InterviewPilot** is now established. The architecture enforces a strict adherence to the **Semantic Theme Requirement**, ensuring a perfectly matching UI across both Light and Dark modes without any hardcoded exceptions.

## Overview of Accomplishments

### 1. Frontend Structure Scaffolding
- Initialized a modern React stack using **Vite + React + TypeScript**.
- Configured **Tailwind CSS** alongside **clsx** and **tailwind-merge** to enable a highly scalable, flexible utility-class component strategy (similar to the standard shadcn/ui pattern).
- Set up a clean `src/components/{ui,layout}` architecture to separate foundational blocks from layout abstractions.

### 2. Semantic Theme Architecture
Rather than writing `bg-white dark:bg-zinc-900` over and over, the system uses CSS variables mapped to Tailwind configuration tokens.

> [!TIP]
> The complete palette configuration lives in `src/index.css` and `tailwind.config.js`. You now use classes like `bg-background`, `text-foreground`, and `border-border`.

### 3. Theme Toggle & Persistence
- Built a highly resilient `ThemeProvider` using React Context.
- Light Mode is enforced as the strict default, bypassing `prefers-color-scheme` to guarantee consistency.
- The `ThemeToggle` component uses `lucide-react` icons (Sun/Moon) with a sleek rotational animation.
- The user's selection is permanently persisted to `localStorage` under `interview-pilot-theme`.

### 4. Foundational Components
Created the essential building blocks for all future pages:
- **Button**: Supports multiple variants (`default`, `destructive`, `outline`, `secondary`, `ghost`, `link`) and sizes. 
- **Card**: Elevated surface structure (`Card`, `CardHeader`, `CardTitle`, `CardDescription`, `CardContent`, `CardFooter`).
- **Badge**: Tiny labels for semantic flagging.
- **Input**: Accessible form inputs with consistent focus rings mapped to the `ring` CSS variable.

### 5. Application Shell
- Built a clean, responsive `Navbar` and `Layout` component that acts as the entry point wrapper in `App.tsx`.
- The top-level `App` demonstrates a dashboard skeleton showcasing the components rendering perfectly in both Light and Dark themes.

## Verification
You can now run `npm run dev` in the `frontend/` directory to see the live application shell in action!

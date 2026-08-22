# 📱 UI Preview - Mobile App Design

## 🎨 Visual Layout Guide

### Home Page Layout
```
┌───────────────────────────────┐
│ ⚡ TKD Analysis    [Multi-Per] │ ← Header
├───────────────────────────────┤
│                               │
│   Analyze Your Technique      │ ← Hero
│   AI-powered analysis         │
│   [📹 Upload New Video →]     │
│                               │
├───────────────────────────────┤
│ ┌─────┐ ┌─────┐ ┌─────┐ ┌───┐│
│ │ 127 │ │87.5 │ │ 45  │ │ 23││ ← Stats
│ │Video│ │Score│ │Sess.│ │M-P││
│ └─────┘ └─────┘ └─────┘ └───┘│
├───────────────────────────────┤
│ Features                      │
│ ┌─────────────────────────┐  │
│ │ 👥 Multi-Person Detect. │  │ ← Feature
│ │ Analyze multiple...     │  │   Cards
│ └─────────────────────────┘  │
│ ┌─────────────────────────┐  │
│ │ ⚡ Real-time Analysis   │  │
│ └─────────────────────────┘  │
├───────────────────────────────┤
│ Recent Analyses    [View All]│
│ ┌──────────────────────────┐ │
│ │🥋 Sparring #12   [92]   │ │ ← Recent
│ │2 hours ago • 👥2        │ │   List
│ └──────────────────────────┘ │
│ ┌──────────────────────────┐ │
│ │🦵 Training        [88]   │ │
│ └──────────────────────────┘ │
├───────────────────────────────┤
│ [🏠] [📤] [📊] [👤]          │ ← Bottom Nav
└───────────────────────────────┘
```

### Upload Page Layout
```
┌───────────────────────────────┐
│ ⚡ TKD Analysis    [Multi-Per] │
├───────────────────────────────┤
│ Analysis Type                 │
│ ┌──────────┐ ┌──────────┐   │
│ │    👤    │ │    👥    │   │ ← Type
│ │  Single  │ │  Multi ✓ │   │   Selector
│ └──────────┘ └──────────┘   │
│ ℹ️ Analyzes all detected...  │
├───────────────────────────────┤
│ Upload Video                  │
│ ┌─────────────────────────┐  │
│ │         📤              │  │
│ │  Drop video here or     │  │ ← Upload
│ │  tap to browse          │  │   Area
│ │  MP4, MOV • Max 500MB   │  │
│ └─────────────────────────┘  │
├───────────────────────────────┤
│ 💡 Tips for Best Results     │
│ ✓ Good lighting              │ ← Tips
│ ✓ Stable camera              │
│ ✓ Clear visibility           │
└───────────────────────────────┘
```

### Analysis Page Layout
```
┌───────────────────────────────┐
│ ⚡ TKD Analysis    [Multi-Per] │
├───────────────────────────────┤
│ 👥 Select Fighter             │
│ ┌──────────────────────────┐ │
│ │ 🥋 Fighter 1    Score: 92│→│ ← Person
│ └──────────────────────────┘ │   Cards
│ ┌──────────────────────────┐ │
│ │ 🦵 Fighter 2    Score: 85│ │
│ └──────────────────────────┘ │
├───────────────────────────────┤
│        ╭─────────╮            │
│       ╱           ╲           │
│      │     92      │          │ ← Score
│      │  Overall    │          │   Circle
│       ╲           ╱           │   (SVG)
│        ╰─────────╯            │
├───────────────────────────────┤
│ 📈 Technique Breakdown        │
│ Balance      94 ████████████▓ │
│ Power        88 ███████████░  │ ← Bars
│ Speed        95 █████████████ │
│ Technique    90 ████████████  │
├───────────────────────────────┤
│ 📊 900  ⚡95  💪88  ⚖️94     │ ← Insights
├───────────────────────────────┤
│ [👁️ View Visualizations]     │
│ [⬇️ Download Report]          │ ← Actions
└───────────────────────────────┘
```

### Profile Page Layout
```
┌───────────────────────────────┐
│ ⚡ TKD Analysis    [Multi-Per] │
├───────────────────────────────┤
│          ╭─────╮              │
│         │  TK  │              │ ← Avatar
│          ╰─────╯              │
│    Taekwondo Athlete          │
│  athlete@tkdanalysis.com      │
├───────────────────────────────┤
│ ┌─────┐ ┌─────┐ ┌─────┐      │
│ │ 127 │ │ 45  │ │ 95  │      │ ← Stats
│ │Video│ │Sess.│ │Best │      │
│ └─────┘ └─────┘ └─────┘      │
├───────────────────────────────┤
│ PREFERENCES                   │
│ ┌──────────────────────────┐ │
│ │ 🌙 Dark Mode    [●──]   │ │ ← Toggle
│ ├──────────────────────────┤ │   Switch
│ │ 🔔 Notifications [──●]  │ │
│ └──────────────────────────┘ │
├───────────────────────────────┤
│ ACCOUNT                       │
│ ┌──────────────────────────┐ │
│ │ 🛡️ Privacy & Security  → │ │
│ ├──────────────────────────┤ │ ← Settings
│ │ ❓ Help & Support      → │ │   Menu
│ ├──────────────────────────┤ │
│ │ ℹ️ About               → │ │
│ └──────────────────────────┘ │
├───────────────────────────────┤
│ [🚪 Log Out]                  │
└───────────────────────────────┘
```

## 🎨 Color Scheme

### Light Mode
```
Background:  ▓▓▓▓ #ffffff
Secondary:   ▓▓▓▓ #f8f9fa
Tertiary:    ▓▓▓▓ #f1f3f5
Text:        ████ #212529
Accent:      ████ #6366f1 → #a855f7 (gradient)
Success:     ████ #10b981
Warning:     ████ #f59e0b
Error:       ████ #ef4444
```

### Dark Mode (Default)
```
Background:  ████ #0f0f0f
Secondary:   ████ #1a1a1a
Tertiary:    ▓▓▓▓ #262626
Text:        ▓▓▓▓ #f5f5f5
Accent:      ████ #818cf8 → #6366f1 (gradient)
Success:     ████ #10b981
Warning:     ████ #f59e0b
Error:       ████ #ef4444
```

## 🎭 Component Showcase

### Buttons
```
Primary:   [⚡ Start Analysis]  ← Gradient + Shadow
Secondary: [👁️ View Results]   ← Outlined
Success:   [✓ Complete]        ← Green gradient
```

### Cards
```
┌─────────────────┐
│ 📊              │
│ Videos Analyzed │  ← Stat Card
│      127        │  (with icon & border)
└─────────────────┘

┌─────────────────┐
│ 👥 Multi-Person │
│ Analyze mult... │  ← Feature Card
│                 │  (with gradient icon)
└─────────────────┘
```

### Progress Bar
```
Stage: Analyzing...    85%
████████████████▓▓▓▓   ← Shimmer effect
          ⚙️           ← Spinner
```

### Score Ring (SVG)
```
        ╭─────╮
       ╱       ╲
      │   92    │      ← Animated
      │Overall  │      SVG circle
       ╲       ╱       with gradient
        ╰─────╯
```

### Toggle Switch
```
Dark Mode    ●──      ON
Notifications ──●     OFF
```

## 📏 Spacing System

```
Micro:   4px   (gaps, padding)
Small:   8px   (card padding)
Medium:  12px  (between elements)
Large:   16px  (section padding)
XLarge:  20px  (page padding)
XXLarge: 24px  (major sections)
Hero:    32px  (hero padding)
```

## 🎯 Touch Targets

```
Minimum: 44px × 44px  (iOS guideline)
Buttons: 48px height  (comfortable)
Icons:   24px size    (readable)
Nav:     56px height  (easy reach)
```

## 🔄 Animation Timing

```
Fast:    0.2s  (hover, tap)
Normal:  0.3s  (transitions)
Slow:    0.5s  (page changes)
Progress: 0.8s (bars, rings)
Shimmer:  2s   (loading)
```

## 📱 Breakpoints

```
Mobile:      0 - 480px   (full width)
Tablet:    481 - 768px   (centered)
Desktop: 769px+          (max 480px)
```

## 🎨 Gradients

```
Primary:  #6366f1 → #a855f7  (45deg)
Success:  #10b981 → #059669  (90deg)
Warning:  #f59e0b → #d97706  (90deg)
Error:    #ef4444 → #dc2626  (90deg)
```

## 🌟 Special Effects

### Glass Morphism (Header/Nav)
```
background: var(--bg-primary)
backdrop-filter: blur(10px)
opacity: 0.98
```

### Neumorphism (Cards)
```
box-shadow: 
  4px 4px 8px rgba(0,0,0,0.1),
  -4px -4px 8px rgba(255,255,255,0.05)
```

### Shimmer (Progress)
```
background: linear-gradient(90deg,
  transparent,
  rgba(255,255,255,0.1),
  transparent
)
animation: shimmer 2s infinite
```

## 🎪 Page Transitions

```
Page Enter:
  opacity: 0 → 1
  transform: translateY(10px) → 0
  duration: 0.3s

Button Press:
  transform: scale(1) → scale(0.98)
  duration: 0.2s

Card Tap:
  background: color1 → color2
  duration: 0.3s
```

## 📊 Typography Scale

```
Headline:   32px  (hero titles)
Title:      24px  (page titles)
Large:      20px  (section headers)
Heading:    18px  (card titles)
Body:       16px  (normal text)
Small:      14px  (descriptions)
Caption:    12px  (labels, meta)
Tiny:       11px  (badges, hints)
```

## 🎯 Icon Usage

```
Navigation:  24px  (bottom nav)
Actions:     20px  (buttons)
Inline:      16px  (text inline)
Decorative:  48px  (hero, features)
```

## 🌈 Status Colors

```
Success:  ✓  #10b981  (completed)
Info:     ℹ️  #6366f1  (info)
Warning:  ⚠️  #f59e0b  (caution)
Error:    ✗  #ef4444  (failed)
```

## 🎨 Design Tokens

```css
/* Radii */
--radius-sm:  8px   (badges)
--radius-md:  12px  (buttons)
--radius-lg:  16px  (cards)
--radius-xl:  20px  (hero)
--radius-full: 50%  (avatars)

/* Shadows */
--shadow-sm:  0 2px 4px rgba(0,0,0,0.1)
--shadow-md:  0 4px 12px rgba(0,0,0,0.15)
--shadow-lg:  0 8px 24px rgba(0,0,0,0.2)

/* Z-Index */
--z-nav:     100  (bottom nav)
--z-header:  100  (top header)
--z-modal:   200  (overlays)
--z-toast:   300  (notifications)
```

---

**Your mobile app UI is pixel-perfect and ready to use!** 🎉

Open: **http://localhost:5174** 📱

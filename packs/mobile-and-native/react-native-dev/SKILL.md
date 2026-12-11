---
name: react-native-dev
description: Build and optimize production React Native and Expo applications. Use when scaffolding Expo Router apps, implementing native navigation, lists (FlashList), Reanimated animations, gestures, styling/NativeWind, Zustand/Jotai/React Query state, React Hook Form + Zod forms, native device capabilities, monorepo config, React Compiler compatibility, Jest/Maestro testing, or EAS deployment.
license: MIT (see LICENSE.txt)
metadata:
  sources: vercel-agent-skills/react-native-skills, minimax-skills/react-native-dev
---

# React Native & Expo Development

Comprehensive guide for building high-performance, native-feeling React Native and Expo applications. Synthesizes Vercel Engineering's prioritized performance/rendering/compiler rules (`rules/*.md` and `AGENTS.md`) with MiniMax's end-to-end Expo Router, state, forms, networking, native capability, testing, and EAS deployment guides (`references/*.md`).

---

## 1. Quick Component & Architecture Preferences

| Purpose | Prefer | Avoid |
|---|---|---|
| Virtualized lists | `FlashList` (`@shopify/flash-list`) or `LegendList` + `memo` items | `FlatList` for large/complex lists |
| Images & SF Symbols | `expo-image` (`source="sf:name"` on iOS) + [Galeria](rules/ui-image-gallery.md) for lightboxes | RN `<Image>` or `expo-symbols` |
| Press & gestures | `Pressable` or `Gesture.Tap` (Gesture Handler) | `TouchableOpacity` / `PanResponder` |
| Audio & Video | `expo-audio`, `expo-video` | `expo-av` (deprecated) |
| Animations | Reanimated 3 (`transform` + `opacity` only) | RN `Animated` API / layout animations |
| Navigation | Native Stack & Native Tabs (`expo-router`) | JS-only navigators |
| Safe area scroll | `contentInsetAdjustmentBehavior="automatic"` | Wrapping scrollable screens in `<SafeAreaView>` |
| Platform check | `process.env.EXPO_OS` | `Platform.OS` |
| Context & State | `React.use()`, Zustand (selectors), Jotai, React Query | Unscoped Context causing tree re-renders |
| Styling & Storage | `StyleSheet.create` or NativeWind v4; MMKV for sync reads | Inline objects in lists; AsyncStorage for hot reads |
| Imports | Direct imports (`src/components/ui/...`) | Barrel `index.ts` re-exports (bloats Metro bundle) |

---

## 2. Project Init & Engineering Workflows (`references/`)

Read the matching reference file before implementing a subsystem:

- **Engineering, Layout, EAS & CI/CD:** [references/engineering.md](references/engineering.md) — directory layout (`app/` kebab-case routes only; `components/ui/`, `stores/`, `services/`), path aliases, Expo Go vs. dev builds, SDK upgrades, EAS Build/Submit, DOM components.
- **Navigation (Expo Router):** [references/navigation.md](references/navigation.md) — Stack, Tabs, NativeTabs (`headerLargeTitle`, `headerBackButtonDisplayMode`), links, modals, sheets, native context menus.
- **UI Components & Safe Areas:** [references/components.md](references/components.md) — FlashList patterns, `expo-image`, safe areas, native controls, blur/glass effects, MMKV/SecureStore.
- **Styling & Theming:** [references/styling.md](references/styling.md) — `StyleSheet.create`, NativeWind v4/Tailwind, platform styles, dark mode.
- **Animations & Gestures:** [references/animations.md](references/animations.md) — Reanimated 3 entering/exiting, shared values, Gesture Handler, scroll-driven effects.
- **State Management:** [references/state-management.md](references/state-management.md) — Zustand (atomic selectors, persist), Jotai (atoms, derived), React Query, Context.
- **Forms & Validation:** [references/forms.md](references/forms.md) — React Hook Form + Zod schemas, multi-step flows, dynamic field arrays.
- **Networking & Offline:** [references/networking.md](references/networking.md) — typed `fetch` wrapper, React Query optimistic updates, auth token refresh, offline queuing, Expo API routes.
- **Native Capabilities:** [references/native-capabilities.md](references/native-capabilities.md) — Camera, location, `use*Permissions` hooks, haptics, notifications, biometrics.
- **Performance Profiling:** [references/performance.md](references/performance.md) — `--profile` workflow, fixing >16ms frames, Metro bundle analysis, TTI, memory leaks.
- **Testing:** [references/testing.md](references/testing.md) — Jest, React Native Testing Library, E2E flows with Maestro.

### New Expo Project Bootstrap
```bash
npx create-expo-app@latest my-app --template blank-typescript && cd my-app
npx expo install expo-router react-native-safe-area-context react-native-screens
npx expo install expo-image react-native-reanimated react-native-gesture-handler
```
Set `"main": "expo-router/entry"` in `package.json`, add `"scheme"` in `app.json`, keep only route files in `app/` (root `app/_layout.tsx` wrapping `GestureHandlerRootView` if using gestures), and test in Expo Go (`npx expo start`) before creating custom dev builds.

---

## 3. Prioritized Engineering Rules (`rules/` & `AGENTS.md`)

For the full compiled rulebook, read [AGENTS.md](AGENTS.md). Individual rules live in `rules/` (see [rules/_sections.md](rules/_sections.md)) and are ordered by runtime/performance impact:

### Critical: Core Rendering & List Performance
- **Rendering:** [rendering-text-in-text-component.md](rules/rendering-text-in-text-component.md) (never render bare strings outside `<Text>`), [rendering-no-falsy-and.md](rules/rendering-no-falsy-and.md) (use `{count > 0 && ...}` or ternary—never `{count && ...}` which crashes on `0` or `""`).
- **Virtualization & Memoization:** [list-performance-virtualize.md](rules/list-performance-virtualize.md), [list-performance-item-memo.md](rules/list-performance-item-memo.md), [list-performance-item-types.md](rules/list-performance-item-types.md).
- **Render Stability:** [list-performance-callbacks.md](rules/list-performance-callbacks.md), [list-performance-inline-objects.md](rules/list-performance-inline-objects.md), [list-performance-function-references.md](rules/list-performance-function-references.md), [list-performance-item-expensive.md](rules/list-performance-item-expensive.md), [list-performance-images.md](rules/list-performance-images.md).

### High: Animation, Scroll & Native Navigation
- **Animation:** [animation-gpu-properties.md](rules/animation-gpu-properties.md) (`transform`/`opacity` only), [animation-derived-value.md](rules/animation-derived-value.md) (`useDerivedValue`), [animation-gesture-detector-press.md](rules/animation-gesture-detector-press.md) (`Gesture.Tap`).
- **Scroll:** [scroll-position-no-state.md](rules/scroll-position-no-state.md) (track scroll in `SharedValue`—never `useState`).
- **Navigation:** [navigation-native-navigators.md](rules/navigation-native-navigators.md).

### Medium: Native UI, State Architecture & React Compiler
- **Native UI:** [ui-expo-image.md](rules/ui-expo-image.md), [ui-image-gallery.md](rules/ui-image-gallery.md), [ui-pressable.md](rules/ui-pressable.md), [ui-safe-area-scroll.md](rules/ui-safe-area-scroll.md), [ui-scrollview-content-inset.md](rules/ui-scrollview-content-inset.md), [ui-menus.md](rules/ui-menus.md), [ui-native-modals.md](rules/ui-native-modals.md), [ui-measure-views.md](rules/ui-measure-views.md) (`onLayout` over `measure()`), [ui-styling.md](rules/ui-styling.md).
- **Design System:** [design-system-compound-components.md](rules/design-system-compound-components.md).
- **State & React Compiler:** [react-state-minimize.md](rules/react-state-minimize.md), [react-state-dispatcher.md](rules/react-state-dispatcher.md), [react-state-fallback.md](rules/react-state-fallback.md), [state-ground-truth.md](rules/state-ground-truth.md), [react-compiler-destructure-functions.md](rules/react-compiler-destructure-functions.md), [react-compiler-reanimated-shared-values.md](rules/react-compiler-reanimated-shared-values.md).

### Low: Monorepo, Imports, JS & Fonts
- **Monorepo:** [monorepo-native-deps-in-app.md](rules/monorepo-native-deps-in-app.md), [monorepo-single-dependency-versions.md](rules/monorepo-single-dependency-versions.md).
- **Dependencies, JS & Fonts:** [imports-design-system-folder.md](rules/imports-design-system-folder.md), [js-hoist-intl.md](rules/js-hoist-intl.md), [fonts-config-plugin.md](rules/fonts-config-plugin.md).

---

## 4. Pre-Ship Checklist

- [ ] Zero `{count && <View />}` or bare text outside `<Text>` crashes.
- [ ] All lists >20 items use `FlashList`/`LegendList` with memoized items, stable callbacks, and `getItemType` where heterogeneous.
- [ ] Scroll views use `contentInsetAdjustmentBehavior="automatic"`; animations touch only `transform`/`opacity` on UI thread.
- [ ] Profiled in `--profile` mode (no >16ms frames), Metro bundle checked for barrel imports, Android R8 enabled.
- [ ] Unit/component tests (RNTL) + Maestro E2E flows passing for critical journeys.

# Comps and the pick sheet

## Build the comps

One standalone HTML file per direction, with each frame wrapped in a theme's root classes. Real content at real volume: one item, a typical number, the most a user will have, and none; the longest text each field allows; then the loading and error states the brief names.

- **Copy the stylesheet first.** Save `stylesheet` from the running dev server beside the comps and link the copy, so a comp does not change while someone else is working. Check that the copy is CSS: a dev server may answer a wrong path with its HTML page. Load the fonts `indexHtml` loads.
- **Check that it holds the components' styles.** Many apps ship only tokens and utilities there and load each component's styles with its code. Then compile the components' own style files unchanged into a second stylesheet, or copy their rules from the running page (`document.styleSheets`).
- **A width is the window's.** Measure the page area in the running app at that window width, with its navigation as the owner has it (a 1280 px window with an open sidebar may leave some 1060 px), and draw the frame at the measured width. Say both numbers on the frame.
- A compiled utility stylesheet carries only the classes the app already uses: lay comps out in inline CSS over the system's tokens (`var(--…)`), never a utility class the app may not ship.
- A comp's own class can collide with a utility of the same name and pick up its rules: prefix comp classes.
- Tokens that resolve only under a theme class render transparent outside it: wrap every frame.
- A token a theme leaves unset may get its value from a component's own fallback (`var(--x, var(--y))`): copy the component's fallback chain, or the comp renders a control with no fill.
- Draw every library component in a comp from its own template and styles, never from memory: a hand-drawn tooltip in a button's colours reads as a second button, and the owner judges the comp on it.
- Show each state a comp includes as it appears in use: a hover-only tooltip appears in one frame, marked as hover, never as part of the resting page.
- Give each frame the height of a real window at that width, so the space one item leaves is seen.

## Capture

Capture with a separate headless browser that has its own profile (the Chrome binary in `workflow.browser.chromeBinary`), never by resizing a window someone shares. Images need no server to open:

```bash
"<browser.chromeBinary>" --headless --hide-scrollbars --user-data-dir="$(mktemp -d)" \
  --window-size=<w>,<h> --virtual-time-budget=5000 --screenshot=<out>.png "file://<comp>.html"
```

Chrome may refuse a window as narrow as a phone: give the frame its own fixed width inside a wider window. With no `chromeBinary`, serve the comp locally and capture it with claude-in-chrome (`save_to_disk`), the frames below only.

**Rendering is cheap; looking is not. Look at least at these,** for each direction and view:

1. The owner's theme: every volume, the longest text and every state, at both widths. Several frames may share one picture while its text stays readable.
2. Each other theme: the typical number, once at each width.
3. Any frame where a theme sets its own font, radius or fallback.

Say in your report which frames you looked at and which were only rendered. Unstyled text means a stylesheet did not load.

## The pick sheet

One HTML page, `pick.html`, beside the images and linking them by relative path, so it opens from disk with nothing running. Its reader is the owner, not a designer: no "direction", "signature", "departure", "gap", "bend", "token" or component names. Say what the reader will see.

1. The page's name and what people come to it for, in a sentence.
2. **Today:** the page as it is now, with the same content as the layouts, or "This page is new". Beside it, **a page next to it** in the app, so the layouts are judged in their company.
3. The layouts, lettered A, B, C, side by side: the idea in a sentence, then the images, the owner's theme first, desktop and phone, one item before many, the longest text last.
4. Under each: what is different from today, anything that has to be made first or changes a rule of the app's look, and what gets worse, if anything.
5. **Questions**, each with what happens on yes and on no. A part of a picture that waits on one is marked in the picture.
6. Which one you suggest and why, in two sentences.
7. How to answer: a letter, a mix ("A with B's header"), or none, with what is wrong.

The dispatcher names the folder. Keep the comps' HTML and stylesheets there too: a mix is made from them.

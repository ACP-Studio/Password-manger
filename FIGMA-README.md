# SafeVault: Figma design files

I cannot create a native Figma file (.fig) or reach your Figma account from here, so the design is delivered as **SVG files that Figma imports as editable layers**. Text stays text, shapes stay vector shapes, and every layer has a readable name.

## What is in this folder

| File | What it is |
|---|---|
| `all-screens.svg` | Every screen on one canvas. Drag this in once to get everything. |
| `00-style-guide.svg` | Colors, type scale, buttons, chips, inputs, tiles, avatars, icons and spacing notes. |
| `01-login.svg` | Login screen (sharp background, frosted card, username + password). |
| `02-classic.svg` | Classic layout: sidebar, list, details. |
| `03-table.svg` | Table layout. |
| `04-spotlight.svg` | Spotlight layout. |
| `05-board.svg` | Board layout, shown with the middle column hovered open. |
| `06-new-item.svg` | New item dialog. |
| `07-appearance.svg` | Appearance dialog (layout picker, blur sliders). |
| `08-change-password.svg` | Change master password dialog. |
| `app-icon.svg` | The app icon as a 1024 px vector. |
| `previews/` | PNG pictures of each screen, so you can see what to expect. |

All names, emails and sites in the screens are **made-up sample data**.

## How to import into Figma

1. Open Figma and create a new **Design file**.
2. Drag the `.svg` files from your folder onto the canvas (or use `all-screens.svg` alone).
3. Each file arrives as a group. Select it and press **Ctrl+Alt+G** (Cmd+Option+G on Mac) to turn it into a **Frame**.
4. Open the Layers panel. Names like `Sidebar`, `Toolbar`, `Button-Lock`, `Chip-Work 4` and `Avatar-github` come from the file.

If you used `all-screens.svg`, ungroup it once (Ctrl+Shift+G) to get each screen as its own group, then frame them.

## Make the glass real (recommended)

SVG cannot carry Figma's live "background blur", so the frosted look is faked with a blurred copy of the picture inside each panel. To make it real:

1. Select a glass panel (for example `Sidebar` > the rounded rectangle with the gradient).
2. Delete the blurred picture layer inside that panel group (the layer named `image` with a clip).
3. Keep the gradient rectangle and the thin border. In the right panel click **+ Effects**, choose **Background blur**, and set it to about **40 to 60**.

## Fonts

The design uses **Segoe UI** (already on Windows). On a Mac, Figma will ask you to replace it. **Inter** is the closest free match.

## Design tokens

| Token | Value |
|---|---|
| Ivory (text, primary button) | `#F2F6EF` |
| Forest (text on ivory) | `#14201A` |
| Clay accent (links) | `#F2A590` |
| Muted text | `#B9C3B8` |
| Sage (avatar) | `#9FB8A8` |
| Avatar green / moss | `#3A4D44` / `#5C7366` |
| Dialog dark | `#0A120F` |
| Glass tint | white 17% to 6% to 12%, diagonal |
| Glass rim | 1 px white at 24% |
| Panel radius | 34 (login card 44, cards 22, pills = height / 2) |
| Row height | 58 (Spotlight rows 66) |
| Avatar size | 38 (list 40, details 54, Spotlight 44) |
| Panel gap / padding | 14 / 18 to 24 |
| Type | Segoe UI: 36 ExtraBold, 21 Bold, 13 Bold, 13 Regular, 11 Regular |

## After importing

- To reuse a button or chip, select it and press **Ctrl+Alt+K** to make it a **Component**.
- To change the background picture, select the picture layer and replace its image fill.
- The screens are 1280 x 760, matching the app's default window (1180 x 700 plus margins).

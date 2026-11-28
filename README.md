# FRIDGEWISE

A shared household inventory and grocery app. Scan products, record expiry dates, and get a warning before someone buys something that's already at home.

**Live app:** https://islomq.github.io/fridgewise/

## Features

- Accounts, households, invite codes and invite links, and owner / member / viewer roles
- Barcode scanning with the camera or from a photo (EAN-13, UPC, QR, GS1 DataMatrix with expiry date and batch number)
- Product lookup in Open Food Facts plus a product catalogue shared between FRIDGEWISE households
- Built-in catalogue of 187 everyday products with English, Uzbek and Russian names: type "sut", "молоко" or "milk" and the form fills itself in. The duplicate warning and the receipt reader understand all three languages.
- Expiry-date OCR: photograph the date, then confirm or edit it. Dates are never guessed.
- Inventory for the refrigerator, freezer, pantry and medicines, with one record per package
- Shared shopping list with duplicate-purchase warnings
- Use First with recipe ideas from what you already have
- Notifications, a savings tracker and receipt scanning
- Live sync between family members' phones (Supabase)
- Interface in English, Oʻzbekcha and Русский, including dates, catalogue product names and recipes
- Five colour themes (Fresh, Midnight, Olive, Golden, Dusk), a 3D fridge on the home screen that opens onto your real stock, and motion that switches off when the device asks for reduced motion

## Two modes

| Mode | When | Data |
|---|---|---|
| **Offline demo** | `config.js` is empty | Stored in one browser only. Open two tabs to demo two family members. |
| **Cloud** | `config.js` has your Supabase URL and key | Synced live between every device, protected by database rules |

## Setting up the cloud (about 5 minutes, free)

1. Create a project at [supabase.com](https://supabase.com) (the free plan is enough).
2. In the project, open **SQL Editor → New query**, paste all of [`supabase/schema.sql`](supabase/schema.sql), and click **Run**.
3. Open **Project Settings → API** and copy the **Project URL** and the **anon public** key.
4. Put them in [`config.js`](config.js):
   ```js
   window.FW_CONFIG = {
     supabaseUrl: 'https://YOUR-PROJECT.supabase.co',
     supabaseAnonKey: 'eyJ...'
   };
   ```
   The anon key is meant to be public: the database rules decide who can read what.
5. Optional but recommended: run [`supabase/seed.sql`](supabase/seed.sql) the same way to load the starter catalogue (187 products) into the shared database.
6. In **Authentication → URL Configuration**, set the **Site URL** to `https://islomq.github.io/fridgewise/` so confirmation and password-reset emails link back to the app.

Optional for a hackathon demo: under **Authentication → Sign In / Providers → Email**, turn off **Confirm email** so new accounts can log in straight away.

## Hosting

GitHub Pages: **Settings → Pages → Deploy from a branch → `main` / root**. Phones only allow camera access over https, which Pages provides.

## Files

- `index.html`: the whole app (HTML, CSS and JavaScript, no build step)
- `config.js`: Supabase connection settings
- `supabase/catalog.py`: the product catalogue. Edit it, then run `python3 supabase/catalog.py` to regenerate `seed.sql` and the list inside `index.html`
- `supabase/seed.sql`: loads the catalogue into Supabase
- `i18n/strings.py`: all Uzbek and Russian translations. Edit, then run `python3 i18n/strings.py` to update `index.html`
- `supabase/schema.sql`: tables, row-level security rules, the join and ownership-transfer functions, and realtime setup

## Not done yet

- Push or email reminders while the app is closed. Reminders currently appear in the app's notification centre. Sending them while it's closed needs a push service or a scheduled job.
- A recipe API. Recipe ideas come from 11 built-in recipes.
- Reading the QR code on Uzbek fiscal receipts. Receipt import uses OCR for now.

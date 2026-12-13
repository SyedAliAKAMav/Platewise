# Platewise.

**Know your plate. Make it yours.**

A mobile-first meal tracker that turns food descriptions into editable ingredient estimates, asks about cooking oils and extras, and finds published recipes from ingredients already in your kitchen.

[Explore the standalone demo](demo.html)

The original downloadable project archive contains the dashboard, meal review and recipe finder screenshots. Binary screenshot uploads are not included in this repository yet.

## Features

- Text-based ingredient matching and editable weights, with 41 generic food references including separate cooked/dry rice and water/oil-packed tuna entries.
- Manual nutrition-label entry per 100 g for unfamiliar or branded foods.
- Questions about oil/butter, sauces and share eaten; unknown extras are explicitly flagged as omitted.
- Optional meal photo preview; the local server can request AI ingredient suggestions after explicit user consent. A photo is not a reliable measurement of portions or hidden ingredients.
- Deterministic energy, protein, carbohydrate, fat and fibre estimates; daily food log, export and deletion.
- Ten source-linked published recipes matched by indexed ingredients. Shows matched, missing and unused ingredients. The indexed list is not the full ingredient list; use the original recipe for quantities, pantry staples and allergens. No generated recipes or copied instructions.


## Run

Open `demo.html` in a browser for the standalone manual version. No installation required. File-based browser storage support varies. Alternatively, use the localhost server (Node.js 20+):

```sh
npm start
```

Visit http://127.0.0.1:8080. No npm dependencies are required. The server listens only on loopback.

### Optional vision AI

The manual version works without an API key. To enable photo-based ingredient suggestions, configure a vision-capable OpenAI API model available to your account, and set your API key **locally**. Do not commit it, put it into the browser, or share it in a chat. API usage is separately billed.

PowerShell example (fill in your own values locally):

```powershell
$env:OPENAI_API_KEY = 'YOUR_KEY'
$env:OPENAI_VISION_MODEL = 'YOUR_VISION_MODEL_ID'
npm start
```

macOS/Linux shells can use the equivalent `export` commands. In the browser, upload an image and explicitly consent before asking for AI suggestions. The server calls the Responses API with `store: false`; provider processing and retention policies still apply. The returned ingredient names and optional portion estimates are suggestions only. Review the food forms and weights and answer the cooking questions before logging. No live AI accuracy testing has been performed.

API reference: https://developers.openai.com/api/docs/guides/images-vision

## Nutrition and recipe data

Nutrition values are small, manually curated, rounded generic prototype estimates, informed by common USDA food-composition references. They are not a comprehensive imported or individually verified USDA dataset. Food form, brand, preparation and carbohydrate/fibre reporting conventions can differ; replace values with packaging data when available. Calories are calculated from each food's reference kcal per 100 g, not by asking a language model to guess calories. The app does not provide dietary goals or clinical recommendations.

Reference: U.S. Department of Agriculture, Agricultural Research Service, FoodData Central, https://fdc.nal.usda.gov/ (consulted December 2026). The recipe index links to ten actual published recipes from Natasha's Kitchen and Good Food; only titles, small ingredient indexes and original matching notes are included. The original publishers own their respective content.

## Engineering

- `engine.js`: pure parser, ingredient reference table, deterministic calculation, recipe ranking.
- `app.js`: browser UI, questions, optional image compression, daily local log.
- `server.js`: allowlisted static files, optional vision integration, request limits and consent checks.
- `tests/`: calculation, parsing, ranking, server and mocked provider tests.

## Verification

Run `npm test`. All 13 automated tests passed in the build environment. The rendered Chromium interface was exercised for sample calculation, oil and portion changes, saving, recipe ranking, photo selection/consent and mobile layout using an in-memory storage shim and mocked vision response. The environment blocked normal browser navigation to local files and localhost; full browser persistence and live vision-provider integration remain to be verified on a local machine. Node HTTP integration tests did exercise the real localhost server.

## Privacy and scope

Meal logs are kept in browser storage (not encrypted); avoid shared browsers if you want privacy. Photos are held in memory and are not saved in the log. No external request is made for manual tracking. If you explicitly opt in to AI analysis, the resized photo and meal text are sent via the local server to the configured provider. There are no real credentials, user data or personal machine paths included in the source. This is a localhost-only portfolio prototype, not a production deployment or a medical device. Production deployment would require authentication, encrypted transport and storage, abuse prevention, deletion policies, a validated food database, accessibility review and further safety/security testing.

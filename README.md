# Platewise.

**Know your plate. Make it yours.**

A mobile-first meal tracker that turns food descriptions into editable ingredient estimates, asks about cooking oils and extras, and finds published recipes from ingredients already in your kitchen. Inspired by CalAi, probably i'm gonna make it a commercial product but for now it's cool.

[Explore the standalone demo](demo.html)

The original downloadable project archive contains the dashboard, meal review and recipe finder screenshots. Binary screenshot uploads are not included in this repository yet.

## Technology stack

| Layer | Technology | Responsibility |
| --- | --- | --- |
| Frontend | JavaScript, HTML5, CSS3 | Meal review, responsive UI, offline calculation and recipe matching |
| API gateway | Node.js | Local HTTP routing and optional vision-provider integration |
| Nutrition service | Python, FastAPI, Pydantic | Typed REST requests, validation and deterministic nutrient calculations |
| Database | SQL, SQLite | 41 reference foods, constrained schema and parameterized queries |
| AI integration | OpenAI Vision API | Optional, consent-based ingredient suggestions |
| Testing | Node.js test runner, Python unittest | Unit, API and database coverage |

The Python/SQLite calculation is available through **Check with Python + SQL** when both local services are running. The offline demo remains usable without a backend. No React dependency or production AI accuracy claim is included.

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

Nutrition values are small, manually curated, rounded generic prototype estimates, informed by common USDA food-composition references. They are not a comprehensive imported or individually verified USDA dataset. Food form, brand, preparation and carbohydrate/fibre reporting conventions can differ; replace values with packaging data when available. Calories are calculated from each food's reference kcal per 100 g, not by asking a language model to guess calories. The app does not provide dietary goals or clinical recommendations. It's just a practical approach how it would actually work. 

Reference: U.S. Department of Agriculture, Agricultural Research Service, FoodData Central, https://fdc.nal.usda.gov/ (consulted December 2026). The recipe index links to ten actual published recipes from Natasha's Kitchen and Good Food(you can add your own favourite); only titles, small ingredient indexes and original matching notes are included. The original publishers own their respective content.

## Full-stack architecture

The browser retains a working offline calculator. For reviewed meals, the **Check with Python + SQL** action sends only ingredient IDs, consumed weights and optional custom label values to a local REST endpoint. The backend recalculates using a SQLite reference catalogue. Both calculations use the same rounded prototype reference values; matching results do not establish clinical or nutritional accuracy.

```mermaid
flowchart LR
    UI["HTML / CSS / JavaScript"] -->|"POST /api/nutrition"| Node["Node.js gateway"]
    Node -->|"Local JSON REST request"| API["Python / FastAPI"]
    API -->|"Parameterized SQL"| DB[("SQLite food catalogue")]
    Node -->|"Optional, consent-based"| Vision["Vision API"]
    UI --> Offline["Local calculation and meal history"]
```

- JavaScript implements the UI, offline nutrition calculations, ingredient parsing and recipe matching.
- Node.js serves the UI, validates and limits requests, forwards nutrition requests to the local Python service and handles optional photo AI.
- FastAPI and Pydantic validate incoming nutrition data and implement the independent calculation service.
- SQLite stores 41 generic reference foods. The schema includes primary keys and nutrient range constraints; lookups use parameterized queries. The database is seeded from the existing JavaScript reference catalogue on startup so the two engines use the same inputs.
- CSS is separated from the primary HTML document. The single-file offline demo is a generated bundle and is marked as such in `.gitattributes`.

### Run the Python + SQL calculation

Requires Python 3.10+ and Node.js 20+. From the repository root:

```sh
python -m venv .venv
```

Activate the environment (Windows PowerShell: `.\.venv\Scripts\Activate.ps1`; macOS/Linux: `source .venv/bin/activate`). Then:

```sh
python -m pip install -r backend/requirements.txt
python -m backend.api
```

Keep this terminal running. In a second terminal:

```sh
npm start
```

Open http://127.0.0.1:8080, enter a meal, review weights and cooking questions, and select **Check with Python + SQL**. The Python service listens at loopback port 8081; its OpenAPI documentation is available at http://127.0.0.1:8081/docs.

Both services are local-only. The Python service is optional: manual browser estimates and the existing Node-only mode continue to work without Python. The standalone `demo.html` is the previous offline build and does not contain the SQL check. Neither backend stores meal histories or photos; the generated database contains reference foods only. The SQL action sends ingredient data to the local service only and is explicitly user-triggered.

### Tests

```sh
npm test
python -m unittest backend.test_api -v
```

13 existing Node.js tests and 5 Python API/database tests passed locally. A live HTTP integration check through Node → FastAPI → SQLite returned 279.34 kcal for a fictional test meal containing 100 g avocado and 13.5 g olive oil, and the separated stylesheet was served successfully. Full browser testing of the new button and live photo recognition remain outstanding.

## Engineering

- `engine.js`: pure parser, ingredient reference table, deterministic calculation, recipe ranking.
- `app.js`: browser UI, questions, optional image compression, daily local log.
- `server.js`: allowlisted static files, optional vision integration, request limits and consent checks.
- `tests/`: calculation, parsing, ranking, server and mocked provider tests.
- `backend/api.py`: Python/FastAPI service with typed request validation and parameterized SQL queries.
- `backend/schema.sql`: reference catalogue schema.
- `backend/test_api.py`: nutrition, custom-label, catalogue and invalid-input tests.
- `styles.css`: primary interface stylesheet.

## Verification

Run `npm test`. All 13 automated tests passed in the build environment. The rendered Chromium interface was exercised for sample calculation, oil and portion changes, saving, recipe ranking, photo selection/consent and mobile layout using an in-memory storage shim and mocked vision response. The environment blocked normal browser navigation to local files and localhost; full browser persistence and live vision-provider integration remain to be verified on a local machine. Node HTTP integration tests did exercise the real localhost server.

## Privacy and scope

Meal logs are kept in browser storage (not encrypted); avoid shared browsers if you want privacy. Photos are held in memory and are not saved in the log. No external request is made for manual tracking. The optional SQL check sends ingredient IDs, weights and custom nutrition values to a loopback-only API; the service does not persist those requests. If you explicitly opt in to AI analysis, the resized photo and meal text are sent via the local server to the configured provider. There are no real credentials, user data or personal machine paths included in the source. This is a localhost-only portfolio prototype, not a production deployment or a medical device. Production deployment would require authentication, encrypted transport and storage, abuse prevention, deletion policies, a validated food database, accessibility review and further safety/security testing.

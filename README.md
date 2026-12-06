# NUUDEL · НҮҮДЭЛ
A bilingual, mission-based 2D educational game about Mongolian nomadic life.
Монгол нүүдэлчин ахуйг танин мэдэх, даалгаварт суурилсан хоёр хэлтэй 2D тоглоом.

## Run locally / Ажиллуулах
Extract the ZIP and open the folder containing `app.py` in Cursor or VS Code.
ZIP-ийг задалж, `app.py` байгаа хавтсаа Cursor эсвэл VS Code-оор нээнэ.

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Deploy / Байршуулах
1. Upload all extracted files and folders to your GitHub repository (not the ZIP itself). Keep the `static`, `.streamlit`, and all `*_component` folders. The `.streamlit/config.toml` enables static image serving. Restart Streamlit after replacing the project.
2. Open https://share.streamlit.io/ and select **Create app**. Choose your repository, branch and `app.py` as the main file.
3. Select Python 3.12 if available, and deploy. Verify the public link before submitting.

Streamlit is the only direct Python dependency. No database, accounts, external translation service or secrets are required.

## How to play / Тоглох заавар
- Choose your language on the opening screen. The English/Монгол button switches languages during play, without resetting the game's stored progress.
- Start with ₮1,000,000. Buy and assemble your ger, then furnish it.
- At your home Market, buy livestock and hay. In Livestock, give hay and water, then collect products from each owned species. Complete all species before starting another care cycle.
- Open the Dairy workshop to make aaruul, urum and tarag. Follow the pictured guided steps. When milk is missing, collect it from your herd first.
- In Orders, check the missing products, fill the crate and deliver. You can also sell individual products from Storage.
- Complete the current objectives to unlock migration. Pack your belongings, herd the animals, choose a campsite and guide the caravan. Use arrow keys / WASD or click the ground. Reassemble the same ger at the new camp; no need to purchase it again.
- Explore other provinces and buy their specialties. Return home for livestock, production and orders. Regional purchases appear in Collection; purchased clothing appears in the wardrobe.
- Discover Mongolia unlocks a new cultural question at every level. There are no waiting timers.
- Exit or a lost browser session resets progress by design. Switching language preserves committed progress; an unfinished interaction may restart if the browser component is remounted.

## Data and limitations / Өгөгдөл ба хязгаарлалт
- `provincial_livestock.csv`: 25 records for leading provinces by livestock species, reported as 2024 data in the prior project. Used to calculate regional discounts. The source data was not independently reverified in this update.
- `regional_missions.csv`: regional game data.
- Prices, rewards and product quantities are fictional game settings. Traditional clothing artwork is inspired by cultural designs, not verified museum reproductions. The map boundaries are approximate and traced from a reference image. Dairy activities are simplified educational simulations, not real recipes.
- Bilingual display uses a local translation dictionary; original identifiers and game data stay Mongolian internally. There is no network translation dependency.
- Tested: 144 Python localization checks, 26 mocked Streamlit render paths, standalone Chromium checks of the four interactive components, including English order delivery and dairy production. These are not a full Streamlit or cloud deployment test. Streamlit was unavailable in the test environment.

## Migration performance update
Ger dismantling and rebuilding run locally in the browser. Each six-part sequence submits one validated completion event rather than six individual events. Other phases submit once on completion. Images are preloaded, movement is faster, and the migration page no longer sends a duplicate background. Changing the language keeps in-progress local migration controls. Full Streamlit deployment performance still needs verification.

## General response-time update
- Landscape images, navigation PNG icons and interactive activity artwork are served separately through Streamlit's static file serving. The browser can reuse versioned images instead of receiving their base64 data on every action.
- The home scene uses a cached, transparent compressed WebP sprite overlay above the landscape; repeated animals reuse a single sprite definition.
- Market and Quest render only their active section, instead of all hidden tabs. Outfit selection and normal language switching use callbacks to avoid a second rerun.
- On an example scene with a furnished ger and 25 animals, the encoded world HTML image payload decreased from 8,085,436 to 252,376 characters (~97% smaller), excluding separately loaded landscape assets. Animal-care arguments excluding translations decreased from 1,072,502 to 997 JSON characters. These are payload comparisons, not measured click latency.
- Python syntax and file references checked; layered scene artwork tested in standalone Chromium with inlined test background. Local HTTP navigation is blocked in this environment, and Streamlit is not installed, so actual static-serving and live UI speed must be verified on your machine or Cloud.
- All server-validated game actions still use Streamlit reruns, so instant response cannot be guaranteed. No extra dependencies.

## Travel adventure update
Select a province, preview its regional goods, choose a temporary rest stop, and pack the two indicated supplies. Drag or tap the items. A short horse animation plays before arrival at the provincial specialty market. The ₮100,000 fare is charged once, after valid completion. Returning home is free. Temporary rest stops do not move the household or advance the season; only seasonal migration does that. Both languages are supported. Travel scenes reuse the existing seasonal backgrounds, not geographically accurate province-specific scenery.

Validation for this update: eight Python travel scenarios covering both rest stops across all four seasons, invalid packing, insufficient funds, duplicate arrival and level locks; standalone Chromium test of packing, language switching and one completion event. Full Streamlit integration/cloud deployment has not been verified in this environment.

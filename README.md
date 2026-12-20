# TIJO_II_Projekt

## Uruchomienie projektu

Backend (w katalogu `Backend`, z kluczem `GEMINI_API_KEY` w pliku `Backend/.env`):

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
uvicorn main:app --reload
```

Frontend (w katalogu `Frontend`):

```bash
npm install
npm run web
```

## Testy

**Testy jednostkowe** sprawdzają pojedyncze klasy (reguły alertów i serwisy pogody, alertów oraz AI) w izolacji, z zewnętrznymi usługami zastąpionymi atrapami. Znajdują się w [Backend/tests/unit](Backend/tests/unit).

**Testy integracyjne** wysyłają żądania HTTP do endpointów API i sprawdzają współpracę wszystkich warstw aplikacji, z zewnętrznymi API (Open-Meteo, Gemini) zasymulowanymi. Znajdują się w [Backend/tests/integration](Backend/tests/integration).

Uruchomienie (w katalogu `Backend`, z aktywnym `.venv`):

```bash
pytest                  # wszystkie testy
pytest -m unit          # tylko jednostkowe
pytest -m integration   # tylko integracyjne
```

## Przypadki testowe
| **ID** | TC001 |
|---|---|
| **Tytuł** | Utworzenie pasieki z poprawnymi danymi |
| **Warunki początkowe** | Backend i frontend są uruchomione, aplikacja jest otwarta na zakładce **Apiaries & Hives** |
| **Kroki testowe** | 1. W polu **Apiary name** wpisz **Pasieka Testowa**.<br>2. W polu **Latitude** wpisz **50.0647**.<br>3. W polu **Longitude** wpisz **19.945**.<br>4. Naciśnij **+ Create Apiary**. |
| **Oczekiwany rezultat** | Wyświetla się komunikat **Created apiary "Pasieka Testowa".**, pasieka jest na liście **Apiaries** i jest zaznaczona, pole nazwy jest puste |

| **ID** | TC002 |
|---|---|
| **Tytuł** | Próba utworzenia pasieki bez nazwy |
| **Warunki początkowe** | Aplikacja jest otwarta na zakładce **Apiaries & Hives** |
| **Kroki testowe** | 1. Pozostaw pole **Apiary name** puste.<br>2. Naciśnij **+ Create Apiary**. |
| **Oczekiwany rezultat** | Wyświetla się błąd **Enter an apiary name.**, lista pasiek się nie zmienia |

| **ID** | TC003 |
|---|---|
| **Tytuł** | Próba utworzenia pasieki ze współrzędnymi poza zakresem |
| **Warunki początkowe** | Aplikacja jest otwarta na zakładce **Apiaries & Hives** |
| **Kroki testowe** | 1. W polu **Apiary name** wpisz **Pasieka Biegun**.<br>2. W polu **Latitude** wpisz **91**.<br>3. W polu **Longitude** wpisz **19.945**.<br>4. Naciśnij **+ Create Apiary**. |
| **Oczekiwany rezultat** | Wyświetla się błąd **Coordinates out of range: latitude must be -90..90, longitude -180..180.**, pasieka nie zostaje utworzona |

| **ID** | TC004 |
|---|---|
| **Tytuł** | Próba utworzenia pasieki z nieliczbowymi współrzędnymi |
| **Warunki początkowe** | Aplikacja jest otwarta na zakładce **Apiaries & Hives** |
| **Kroki testowe** | 1. W polu **Apiary name** wpisz **Pasieka X**.<br>2. W polu **Latitude** wpisz **abc**.<br>3. W polu **Longitude** wpisz **19.945**.<br>4. Naciśnij **+ Create Apiary**. |
| **Oczekiwany rezultat** | Wyświetla się błąd **Enter valid numeric latitude and longitude.**, pasieka nie zostaje utworzona |

| **ID** | TC005 |
|---|---|
| **Tytuł** | Dodanie ula do pasieki |
| **Warunki początkowe** | Istnieje pasieka **Pasieka Testowa** (TC001) i jest zaznaczona |
| **Kroki testowe** | 1. W sekcji **Add Hive to Current Apiary** wpisz nazwę ula **Ul 1**.<br>2. Pozostaw typ ula **Dadant**.<br>3. Naciśnij **+ Add Hive**. |
| **Oczekiwany rezultat** | Wyświetla się komunikat **Added "Ul 1" to the selected apiary.**, ul jest na liście **Hives in Pasieka Testowa**, licznik w zakładce **Apiaries & Hives (n)** rośnie o 1 |

| **ID** | TC006 |
|---|---|
| **Tytuł** | Próba dodania ula bez nazwy |
| **Warunki początkowe** | Istnieje zaznaczona pasieka |
| **Kroki testowe** | 1. Pozostaw pole nazwy ula puste.<br>2. Naciśnij **+ Add Hive**. |
| **Oczekiwany rezultat** | Wyświetla się błąd **Enter a hive name or number.**, lista uli się nie zmienia |

| **ID** | TC007 |
|---|---|
| **Tytuł** | Pobranie pogody i oceny alertów |
| **Warunki początkowe** | Istnieje pasieka **Pasieka Testowa** (50.0647, 19.945) z ulem **Ul 1**, backend jest uruchomiony |
| **Kroki testowe** | 1. Przy ulu **Ul 1** naciśnij **Inspect**.<br>2. Na zakładce **Inspection & AI** naciśnij **Refresh Weather**.<br>3. Otwórz w przeglądarce **http://127.0.0.1:8000/weather/alerts?lat=50.0647&lon=19.945**.<br>4. Porównaj dane z aplikacji z odpowiedzią API. |
| **Oczekiwany rezultat** | Wyświetla się temperatura, wiatr i opad oraz baner z oceną: **Good conditions for an inspection.**, **Inspection possible with caution.** lub **Inspection not recommended.**; lista alertów i wartości są zgodne z odpowiedzią API |

| **ID** | TC008 |
|---|---|
| **Tytuł** | Alert zagrożenia w zimnej lokalizacji |
| **Warunki początkowe** | Aplikacja jest otwarta na zakładce **Apiaries & Hives**, backend jest uruchomiony |
| **Kroki testowe** | 1. Utwórz pasiekę **Stacja Concordia** o współrzędnych **-75.1**, **123.35**.<br>2. Dodaj do niej ul **Ul Polarny**.<br>3. Przy ulu **Ul Polarny** naciśnij **Inspect**.<br>4. Sprawdź sekcję pogody. |
| **Oczekiwany rezultat** | Temperatura jest ujemna, baner wyświetla **Inspection not recommended.**, na liście jest alert **DANGER** zakończony tekstem **Do not open the hive.** |

| **ID** | TC009 |
|---|---|
| **Tytuł** | Pobranie pogody przy wyłączonym backendzie |
| **Warunki początkowe** | Istnieje pasieka z ulem, backend jest zatrzymany |
| **Kroki testowe** | 1. Przejdź na zakładkę **Inspection & AI**.<br>2. Naciśnij **Refresh Weather**. |
| **Oczekiwany rezultat** | Wyświetla się sekcja **Error** z komunikatem o błędzie połączenia (np. **Failed to fetch**), zamiast pogody wyświetla się **Weather not loaded yet (offline or backend unavailable).**, aplikacja działa dalej |

| **ID** | TC010 |
|---|---|
| **Tytuł** | Zapis przeglądu bez analizy AI |
| **Warunki początkowe** | Wybrany jest ul **Ul 1**, aplikacja jest na zakładce **Inspection & AI** |
| **Kroki testowe** | 1. Ustaw: matka **yes**, czerw **healthy**, zapasy **low**, zachowanie **calm**.<br>2. W polu **Additional Note** wpisz **Sprawdzono 8 ramek, brak oznak warrozy.**<br>3. Naciśnij **Save Without AI**. |
| **Oczekiwany rezultat** | Wyświetla się komunikat **Saved inspection for Ul 1.**, licznik **Hive History (n)** rośnie o 1, nowy wpis zawiera wybrane opcje i notatkę, pole notatki jest puste |

| **ID** | TC011 |
|---|---|
| **Tytuł** | Próba zapisu przeglądu bez notatki |
| **Warunki początkowe** | Wybrany jest ul, aplikacja jest na zakładce **Inspection & AI** |
| **Kroki testowe** | 1. Pozostaw pole **Additional Note** puste.<br>2. Naciśnij **Save Without AI**.<br>3. Naciśnij **Analyze with AI & Save**. |
| **Oczekiwany rezultat** | Po kroku 2 wyświetla się błąd **Enter a note or observations for the inspection.**, po kroku 3 błąd **Enter a note before running AI analysis.**, historia przeglądów się nie zmienia |

| **ID** | TC012 |
|---|---|
| **Tytuł** | Analiza AI i zapis przeglądu |
| **Warunki początkowe** | Backend działa z poprawnym kluczem **GEMINI_API_KEY**, wybrany jest ul **Ul 1**, pogoda jest pobrana |
| **Kroki testowe** | 1. Ustaw: matka **no**, czerw **sparse**, zapasy **low**, zachowanie **agitated**.<br>2. W polu **Additional Note** wpisz **Nie widziano matki, mało czerwiu, pszczoły nerwowe.**<br>3. Naciśnij **Analyze with AI & Save**.<br>4. Poczekaj na wynik. |
| **Oczekiwany rezultat** | Wyświetla się sekcja **AI Result · Risk: MEDIUM** lub **HIGH** z podsumowaniem, **Weather Impact** i **Recommended Actions**; komunikat **AI analysis saved for Ul 1.**; nowy wpis w historii zawiera linię **AI [poziom]: podsumowanie** |

| **ID** | TC013 |
|---|---|
| **Tytuł** | Analiza AI bez skonfigurowanego klucza Gemini |
| **Warunki początkowe** | Backend jest uruchomiony bez **GEMINI_API_KEY**, wybrany jest ul |
| **Kroki testowe** | 1. W polu **Additional Note** wpisz **Przegląd kontrolny.**<br>2. Naciśnij **Analyze with AI & Save**. |
| **Oczekiwany rezultat** | Wyświetla się błąd **GEMINI_API_KEY is not configured.**, wynik AI się nie pojawia, w historii nie ma nowego wpisu |

| **ID** | TC014 |
|---|---|
| **Tytuł** | Zachowanie danych po odświeżeniu strony |
| **Warunki początkowe** | Wykonane są TC001, TC005 i TC010 |
| **Kroki testowe** | 1. Naciśnij **F5** w przeglądarce.<br>2. Sprawdź listę pasiek, uli i historię przeglądów. |
| **Oczekiwany rezultat** | Pasieka **Pasieka Testowa**, ul **Ul 1** i zapisany przegląd są widoczne, pogoda dla pierwszej pasieki ładuje się automatycznie |

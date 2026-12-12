# gk2_quicksave

Nieoficjalny szybki zapis F5 dla Graveyard Keeper 2, GOG **1.013.6.4038afd58a**. Wariant samodzielny nie zmienia materiałów ani shaderów wody.

- F5 zapisuje bieżący slot bez spania, z blokadami dla niebezpiecznych stanów.
- Powiadomienie `Gra zapisana pomyślnie` po potwierdzonym sukcesie przez system zapisu.
- Diagnostyka logu i zmian plików oraz oryginalny mechanizm kopii zapasowych.

## Instalacja i aktualizacja z katalogu `mody` (zalecana)

1. Zamknij grę i GOG Galaxy. Zabezpiecz grę oraz zapisy, np. narzędziem [gk2_backupzip](https://github.com/sliferek2-cmyk/gk2_backupzip).
2. W katalogu gry, obok `GraveyardKeeper2.exe`, utwórz folder `mody`.
3. Pobierz [ZIP z repozytorium](https://github.com/sliferek2-cmyk/gk2_quicksave/archive/refs/heads/main.zip) i wypakuj cały folder do `mody`.
4. Uruchom `Zbuduj-i-zainstaluj.cmd` (wymagany Python 3.8+). Katalog gry jest wykrywany automatycznie z położenia instalatora, bez okna wyboru i bez przeszukiwania dysków.
5. Sprawdź wyświetlony wariant i potwierdź `TAK` dopiero po wykonaniu backupu. Instalator wywołuje dotychczasowy generator `build.py`, sprawdza jego wynik i kopiuje zweryfikowany DLL do `Managed`.

```text
Graveyard Keeper 2/
├── GraveyardKeeper2.exe
├── GraveyardKeeper2_Data/
└── mody/
    └── gk2_quicksave-main/
        ├── Zbuduj-i-zainstaluj.cmd
        ├── install.py
        └── build.py
```

Przy następnej aktualizacji wypakuj nowy ZIP do `mody` i uruchom jego własny instalator. Jeśli projekt jest poza katalogiem gry, możesz przeciągnąć folder gry na plik CMD lub przekazać jego ścieżkę jako argument.

**Zabezpieczenia:** skrypt obsługuje wyłącznie rozpoznane SHA-256 kompilacji opisanej w tym repozytorium. Zachowuje bieżący DLL i plik wejściowy w `mody/_kopie_dll/<SHA-256>/Assembly-CSharp.dll`, bez nadpisywania wcześniejszych kopii. Jeśli potrzebny jest oryginał, szuka go także w `Managed/Assembly-CSharp.dll.original`, `Managed/Assembly-CSharp.original.dll` i `input/Assembly-CSharp.dll`. Gdy go nie ma, instalacja zostaje przerwana. Kopie DLL nie zastępują backupu całej gry i zapisów.

Jeżeli jest już zainstalowany Water Fix, skrypt nie usunie go: skieruje do połączonego projektu [gk2_fixes](https://github.com/sliferek2-cmyk/gk2_fixes). Jeżeli QuickSave v2 jest już obecny (również z Water Fix), niczego nie podmienia.

Dotychczasowe budowanie ręczne poniżej nadal działa. Nowy instalator wymaga testu na Windows; nie zmieniono generatora ani logiki poprawek.

## Budowanie (Python 3)

Zamknij grę i GOG Galaxy, zabezpiecz zapisy oraz oryginalny DLL. W katalogu repozytorium:

```powershell
python build.py "D:\GOG Games\Graveyard Keeper 2\GraveyardKeeper2_Data\Managed\Assembly-CSharp.dll.original"
```

Wskaż faktyczną ścieżkę do oryginalnej biblioteki. Wynik `build/v2/Assembly-CSharp.dll` podmień w `Managed` dopiero po wykonaniu backupu. Nie nadpisuj kopii oryginału. Generator sprawdza dokładny SHA-256 wejścia i wyjścia, strukturę PE/CLI i IL. `--variant v1` dostępny historycznie, niezalecany (F5 nie działał w teście).

## Połączenie z Water Fix

Jeśli potrzebujesz również poprawki wody, uruchom generator z `gk2_water_fix`, przekazując zbudowane `build/v2/Assembly-CSharp.dll` jako wejście. Zainstaluj tylko wynik połączony. Nie podmieniaj kolejno dwoma niezależnymi DLL, ponieważ drugi nadpisze pierwszy.

## Diagnostyka i backup

- `scripts/Monitor-GK2.ps1`: monitor F5. Rozpoznaje samodzielne v2 i wariant połączony.
- `scripts/Backup-GK2.ps1`: kopia zapisów i ustawień.
- `scripts/Backup_GK2.cmd`: pełna kopia gry bez kompresji.
- [gk2_backupzip](https://github.com/sliferek2-cmyk/gk2_backupzip): pełna kopia gry i zapisów w ZIP z kontrolą SHA-256, rozwijana w osobnym repozytorium. Wypakuj tamto repozytorium do `mody` w katalogu gry i uruchom `Backup_GK2_ZIP.cmd` przed aktualizacją po zamknięciu gry i GOG Galaxy. Katalog gry zostanie wykryty automatycznie. Archiwum pozostaw poza katalogiem gry. Kopia na tym samym dysku nie chroni przed awarią dysku. Skrypty Windows nie były uruchamiane testowo w naszym środowisku.

## Status testów

Poprzedni wariant połączony v2 potwierdził zapis na dysku. Samodzielny wariant przeszedł weryfikację statyczną; wymaga testu w grze. Widoczność powiadomienia oraz wczytanie pełnego postępu po F5 pozostają do potwierdzenia. Zapis nadpisuje aktywny slot, nie tworzy osobnego slotu. Nie zmieniano logiki AfterSleep przy wczytywaniu.

[Diagnostyka i testy](docs/TESTING.md) · [Analiza techniczna](docs/TECHNICAL.md) · [SHA-256](docs/SHA256.md)

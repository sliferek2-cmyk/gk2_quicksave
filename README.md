# gk2_quicksave

Nieoficjalny szybki zapis F5 dla Graveyard Keeper 2, GOG **1.013.6.4038afd58a**. Wariant samodzielny nie zmienia materiałów ani shaderów wody.

- F5 zapisuje bieżący slot bez spania, z blokadami dla niebezpiecznych stanów.
- Powiadomienie `Gra zapisana pomyślnie` po potwierdzonym sukcesie przez system zapisu.
- Diagnostyka logu i zmian plików oraz oryginalny mechanizm kopii zapasowych.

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
- [gk2_backupzip](https://github.com/sliferek2-cmyk/gk2_backupzip): pełna kopia gry i zapisów w ZIP z kontrolą SHA-256, rozwijana w osobnym repozytorium. Pobierz stamtąd `Backup_GK2_ZIP.cmd`, skopiuj na pulpit i uruchom przed aktualizacją po zamknięciu gry i GOG Galaxy. Kopia na tym samym dysku nie chroni przed awarią dysku. Skrypty Windows nie były uruchamiane testowo w naszym środowisku.

## Status testów

Poprzedni wariant połączony v2 potwierdził zapis na dysku. Samodzielny wariant przeszedł weryfikację statyczną; wymaga testu w grze. Widoczność powiadomienia oraz wczytanie pełnego postępu po F5 pozostają do potwierdzenia. Zapis nadpisuje aktywny slot, nie tworzy osobnego slotu. Nie zmieniano logiki AfterSleep przy wczytywaniu.

[Diagnostyka i testy](docs/TESTING.md) · [Analiza techniczna](docs/TECHNICAL.md) · [SHA-256](docs/SHA256.md)

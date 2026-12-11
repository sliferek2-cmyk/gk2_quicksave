# Analiza techniczna QuickSave

## QuickSave v1

Kod w `MainGame.Update` (token `0x06003421`) zachowuje dwa oryginalne wywołania aktualizacji. Sprawdza `Input.GetKeyDown` dla wartości `286` (F5) i warunki rozgrywki, po czym wywołuje `SaveSystem.Save` (`0x060022F7`) z bieżącym slotem i stanem gry. Zmienione ciało metody umieszczono w wolnym obszarze sekcji `.text` i zaktualizowano RVA oraz rozmiar wirtualny sekcji. Nie zmieniano oryginalnego ciała `SaveSystem.Save`.

## QuickSave v2

Utworzono sekcję PE `.gk2mod` oraz dołączono nowy typ metadanych `GK2QuickSaveDiagnostics`, pola statyczne `Loaded`, `SaveSucceeded` i metody `OnSuccess`, `OnFailure`. Metoda `MainGame.Update` została przekierowana na nowe ciało. Zachowano poprzednie indeksy metadanych i oryginalne wywołania aktualizacji.

Przebieg:

1. Jednorazowy wpis `ACTIVE - F5 ready`.
2. Wykrycie F5 i wpis `F5 detected`.
3. Weryfikacja stanu gry, pauzy, zamykania, aktywnego slotu, `GameSave`, kontrolera gracza, sterowania, sceny, maszyny stanów i energii. Dopuszczone są zwykłe stany swobodny i pracy; sen, odpoczynek oraz przejście snu są blokowane. Odmowa podaje powód.
4. Wywołanie istniejącego `SaveSystem.Save` z callbackami sukcesu i błędu.
5. Callback sukcesu ustawia flagę i wpis `SUCCESS`; po powrocie z funkcji zapisu kod próbuje wyświetlić `Gra zapisana pomyślnie` przez istniejący mechanizm UI. W razie braku UI zapis pozostaje pomyślny.
6. Oryginalne ticki aktualizacji nadal wykonywane.

Zmieniono dostępność jednej metody powiadomienia (`0x06003ECD`) z private na assembly/internal. Kod `SaveSystem.Save` oraz zapisu podczas snu pozostawiono niezmieniony. Istniejąca obsługa `AfterSleep` przy wczytaniu nie została zmodyfikowana. F5 nadpisuje aktywny slot i korzysta z oryginalnego mechanizmu kopii zapasowych; nie tworzy osobnego slotu quicksave.

## Weryfikacja

W samodzielnych wariantach nie zmieniamy PlatformFeatures.GetWaterMaterialType. Weryfikatory sprawdzaja zachowanie SaveSystem.Save i metadanych. W v2 sprawdzono wszystkie pozostale oryginalne ciala metod. V1 pozostaje wariantem historycznym.

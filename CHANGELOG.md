# Historia zmian

## Rozdzielenie projektu

- Samodzielny QuickSave v2 nie zmienia wody. V1 zachowano historycznie.
- Monitor rozpoznaje v2 samodzielne oraz v2 z Water Fix.
- Dodano skrypty backupu pełnego i ZIP.
- Samodzielne DLL sprawdzone statycznie, nie w grze.

## QuickSave F5 v2 + Water Fix (historyczny pakiet) — 11 grudnia 2026

- Zachowano poprawkę Water Fix.
- Dodano dziennik aktywacji, wykrycia F5, odmowy z podaniem przyczyny, rozpoczęcia oraz wyniku zapisu.
- Dopuszczono zwykły stan pracy gracza oprócz swobodnego poruszania się.
- Dodano dwa callbacki oryginalnej funkcji zapisu oraz powiadomienie `Gra zapisana pomyślnie` po potwierdzonym sukcesie.
- Pozostawiono zabezpieczenia dotyczące pauzy, ładowania, snu, braku aktywnej sceny lub slotu, wyłączonych kontrolek i stanów specjalnych.
- Dodano monitor PowerShell. Test użytkownika potwierdził zapis na dysku.
- Nadal do sprawdzenia: wczytanie pełnego postępu, widoczność powiadomienia oraz zachowanie po wczytaniu w nietypowych stanach.

## QuickSave F5 v1 + Water Fix (historyczny pakiet) — 11 grudnia 2026

- Dodano wywołanie `SaveSystem.Save` po F5 w `MainGame.Update`, zachowując poprzednią poprawkę wody.
- Wprowadzono warunki ograniczające zapis do bezpiecznego stanu gry.
- W teście użytkownika F5 nie zapisywał. Brak diagnostyki uniemożliwił jednoznaczne ustalenie, który warunek lub inna przyczyna uniemożliwiła zapis.
- Wersja historyczna, zastąpiona przez v2.

